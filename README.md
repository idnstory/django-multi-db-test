# Django Multi-Database 가이드

Django ORM의 `using()` 메서드를 활용한 멀티 데이터베이스 사용법을 학습하기 위한 프로젝트입니다.

## 프로젝트 구조

```
django_multi_db/
├── config/          # Django 프로젝트 설정
│   └── settings.py  # 멀티 DB 설정 포함
├── books/           # 도서 관리 앱
│   ├── models.py    # Library, Author, Book 모델
│   └── admin.py     # Admin 설정
├── pyproject.toml   # Poetry 의존성 관리
└── env.example      # 환경변수 예시 파일
```

## 모델 구조

### Library (도서관)
- 도서관 기본 정보 (이름, 주소, 전화번호, 설립일)

### Author (저자)
- 저자 정보 (이름, 생년월일, 국적, 약력)
- **외래키**: Library (소속 도서관)

### Book (도서)
- 도서 정보 (제목, ISBN, 출판일, 가격, 페이지 수, 설명)
- **외래키**: Author (저자)

## 설치 및 실행

### 1. 의존성 설치

```bash
poetry install
```

### 2. 환경변수 설정

`env.example` 파일을 복사하여 `.env` 파일을 생성하고 PostgreSQL 접속 정보를 설정합니다.

```bash
cp env.example .env
```

`.env` 파일 내용:
```env
# Database 1 (Default)
DB1_NAME=django_db1
DB1_USER=postgres
DB1_PASSWORD=your_password
DB1_HOST=localhost
DB1_PORT=5432

# Database 2 (Secondary)
DB2_NAME=django_db2
DB2_USER=postgres
DB2_PASSWORD=your_password
DB2_HOST=localhost
DB2_PORT=5432
```

### 3. PostgreSQL 데이터베이스 생성

```bash
# PostgreSQL에 접속
psql -U postgres

# 데이터베이스 생성
CREATE DATABASE django_db1;
CREATE DATABASE django_db2;
```

### 4. 마이그레이션

**중요**: Database Router가 설정되어 있으므로 각 DB에 적절한 테이블만 생성됩니다.

```bash
# 마이그레이션 파일 생성
poetry run python manage.py makemigrations

# default DB에 마이그레이션 (admin, auth 등 Django 기본 앱)
poetry run python manage.py migrate

# secondary DB에 마이그레이션 (books 앱)
poetry run python manage.py migrate --database=secondary
```

**Router 설정 덕분에:**
- `migrate` → default DB에 Django 기본 앱들만 마이그레이션
- `migrate --database=secondary` → secondary DB에 books 앱만 마이그레이션

### 5. 더미 데이터 생성

```bash
# secondary 데이터베이스에 더미 데이터 생성 (Router 설정으로 기본값)
poetry run python manage.py seed_data

# default 데이터베이스에 더미 데이터 생성
poetry run python manage.py seed_data --database=default

# 생성할 데이터 개수 지정
poetry run python manage.py seed_data --libraries=10 --authors-per-library=5 --books-per-author=3
```

옵션:
- `--database`: 데이터를 생성할 DB (default 또는 secondary, 기본값: secondary)
- `--libraries`: 생성할 도서관 수 (기본값: 5)
- `--authors-per-library`: 도서관당 저자 수 (기본값: 3)
- `--books-per-author`: 저자당 도서 수 (기본값: 4)

### 6. 슈퍼유저 생성

```bash
poetry run python manage.py createsuperuser
```

### 7. 개발 서버 실행

```bash
poetry run python manage.py runserver
```

## Django ORM using() 사용법

### 기본 개념

Django는 기본적으로 `default` 데이터베이스를 사용합니다. 다른 데이터베이스를 사용하려면 `using()` 메서드를 사용해야 합니다.

## Database Router 설정 (자동 라우팅)

**이 프로젝트에는 Database Router가 이미 설정되어 있습니다!**

`config/database_router.py`에 정의된 라우터가 자동으로:
- **books 앱의 모든 모델** → `secondary` DB로 라우팅
- **그 외 앱 (admin, auth 등)** → `default` DB로 라우팅

### Database Router 동작

```python
from books.models import Library

# using()을 명시하지 않아도 자동으로 secondary DB 사용!
library = Library.objects.create(
    name="자동 라우팅 도서관",
    address="서울시 강남구",
    phone="02-1234-5678",
    established_date="2020-01-01"
)

# 조회도 자동으로 secondary DB에서 수행
libraries = Library.objects.all()  # secondary DB에서 조회
print(libraries.count())

# 명시적으로 다른 DB를 사용하고 싶다면 using() 사용
libraries_from_default = Library.objects.using('default').all()
```

### Router 비활성화하고 수동으로 using() 사용하기

Router를 비활성화하려면 `config/settings.py`에서:

```python
# DATABASE_ROUTERS를 주석 처리하거나 삭제
# DATABASE_ROUTERS = [
#     'config.database_router.BooksRouter',
#     'config.database_router.DefaultRouter',
# ]
```

### Router 커스터마이징

특정 앱이나 모델을 다른 DB로 라우팅하고 싶다면 `config/database_router.py` 수정:

```python
class BooksRouter:
    route_app_labels = {'books', 'your_app'}  # 앱 추가
    
    def db_for_read(self, model, **hints):
        if model._meta.app_label in self.route_app_labels:
            return 'secondary'  # 또는 다른 DB 이름
        return None
```

### 1. 데이터 조회 (Read)

```python
from books.models import Library, Author, Book

# default 데이터베이스에서 조회
libraries = Library.objects.all()

# secondary 데이터베이스에서 조회
libraries = Library.objects.using('secondary').all()

# 특정 객체 조회
library = Library.objects.using('secondary').get(id=1)
```

### 2. 데이터 생성 (Create)

```python
# default 데이터베이스에 저장
library = Library(
    name="중앙도서관",
    address="서울시 강남구",
    phone="02-1234-5678",
    established_date="2020-01-01"
)
library.save()

# secondary 데이터베이스에 저장
library = Library(
    name="시립도서관",
    address="서울시 서초구",
    phone="02-8765-4321",
    established_date="2021-01-01"
)
library.save(using='secondary')
```

### 3. 데이터 수정 (Update)

```python
# default 데이터베이스의 객체 수정
library = Library.objects.get(id=1)
library.name = "새로운 도서관명"
library.save()

# secondary 데이터베이스의 객체 수정
library = Library.objects.using('secondary').get(id=1)
library.name = "수정된 도서관명"
library.save(using='secondary')
```

### 4. 데이터 삭제 (Delete)

```python
# default 데이터베이스에서 삭제
library = Library.objects.get(id=1)
library.delete()

# secondary 데이터베이스에서 삭제
library = Library.objects.using('secondary').get(id=1)
library.delete(using='secondary')
```

### 5. 외래키 관계에서 using() 사용

```python
# secondary DB에서 Library 조회
library = Library.objects.using('secondary').get(id=1)

# 같은 DB에 Author 생성
author = Author(
    name="홍길동",
    nationality="한국",
    library=library
)
author.save(using='secondary')

# 역참조로 조회
authors = library.authors.using('secondary').all()

# Book 생성
book = Book(
    title="Django 완벽 가이드",
    isbn="9781234567890",
    published_date="2024-01-01",
    price=35000,
    pages=500,
    author=author
)
book.save(using='secondary')

# 역참조로 조회
books = author.books.using('secondary').all()
```

### 6. Bulk 작업

```python
# default DB에 bulk create
Library.objects.bulk_create([
    Library(name="도서관1", address="주소1", phone="010-1111-1111", established_date="2020-01-01"),
    Library(name="도서관2", address="주소2", phone="010-2222-2222", established_date="2021-01-01"),
])

# secondary DB에 bulk create
Library.objects.using('secondary').bulk_create([
    Library(name="도서관3", address="주소3", phone="010-3333-3333", established_date="2022-01-01"),
    Library(name="도서관4", address="주소4", phone="010-4444-4444", established_date="2023-01-01"),
])
```

### 7. 트랜잭션

```python
from django.db import transaction

# default DB 트랜잭션
with transaction.atomic():
    library = Library.objects.create(...)
    author = Author.objects.create(library=library)

# secondary DB 트랜잭션
with transaction.atomic(using='secondary'):
    library = Library.objects.using('secondary').create(...)
    author = Author.objects.using('secondary').create(library=library)
```

## 주의사항

### Database Router 사용 시

1. **자동 라우팅**: books 앱 모델은 자동으로 secondary DB를 사용합니다.
2. **명시적 using()**: 다른 DB를 사용하고 싶다면 `using()`을 명시하세요.
3. **외래키 관계**: 외래키로 연결된 모델들은 같은 데이터베이스에 있어야 합니다.
4. **마이그레이션**: 각 데이터베이스마다 별도로 마이그레이션을 실행해야 합니다.
   - `migrate` → default DB (Django 기본 앱)
   - `migrate --database=secondary` → secondary DB (books 앱)

### Router 비활성화 시 (수동 using() 사용)

1. **외래키 관계**: 외래키로 연결된 모델들은 같은 데이터베이스에 저장해야 합니다.
2. **일관성 유지**: 조회, 생성, 수정, 삭제 시 항상 같은 데이터베이스를 사용하세요.
3. **마이그레이션**: 각 데이터베이스마다 별도로 마이그레이션을 실행해야 합니다.
4. **역참조 시**: 역참조로 조회할 때도 `using()`을 명시해야 합니다.

## 테스트

### 1. 더미 데이터로 빠른 테스트

```bash
# secondary DB에 더미 데이터 생성 (Router 설정으로 자동)
poetry run python manage.py seed_data

# Django Shell에서 확인
poetry run python manage.py shell
```

```python
from books.models import Library, Author, Book

# Router가 설정되어 있어서 using() 없이도 secondary DB 사용!
print(f"Secondary DB - 도서관: {Library.objects.count()}")
print(f"Secondary DB - 저자: {Author.objects.count()}")
print(f"Secondary DB - 도서: {Book.objects.count()}")

# 특정 도서관의 저자와 책 조회 (자동으로 secondary DB)
library = Library.objects.first()
print(f"\n도서관: {library.name}")
print(f"소속 저자: {library.authors.count()}명")

author = library.authors.first()
print(f"저자: {author.name}")
print(f"저서: {author.books.count()}권")

# 명시적으로 다른 DB를 사용하고 싶다면
print(f"\nDefault DB - 도서관: {Library.objects.using('default').count()}")
```

### 2. 수동으로 데이터 생성 테스트

```bash
poetry run python manage.py shell
```

```python
from books.models import Library, Author, Book
from datetime import date

# Router 덕분에 using() 없이도 자동으로 secondary DB에 저장!
library = Library(
    name="테스트 도서관",
    address="서울시 강남구 테헤란로 123",
    phone="02-1234-5678",
    established_date=date(2020, 1, 1)
)
library.save()  # 자동으로 secondary DB

author = Author(
    name="김작가",
    nationality="한국",
    birth_date=date(1980, 5, 15),
    library=library
)
author.save()  # 자동으로 secondary DB

book = Book(
    title="Django ORM 마스터하기",
    isbn="9781234567890",
    published_date=date(2024, 1, 1),
    price=35000,
    pages=500,
    author=author
)
book.save()  # 자동으로 secondary DB

# 조회 (자동으로 secondary DB)
print(Library.objects.count())
print(Author.objects.count())
print(Book.objects.count())

# 원한다면 명시적으로 using()도 가능
print(Library.objects.using('secondary').count())
```

## 기술 스택

- Python 3.10+
- Django 5.2.8
- PostgreSQL
- Poetry (의존성 관리)

## 라이센스

MIT License

