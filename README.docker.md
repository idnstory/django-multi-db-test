# Docker를 사용한 실행 가이드

## 사전 요구사항

- Docker
- Docker Compose

## 빠른 시작

### 1. Docker 컨테이너 빌드 및 실행

```bash
docker-compose up --build
```

이 명령어는:
- PostgreSQL 두 개의 데이터베이스 컨테이너 시작 (db1: 포트 1001, db2: 포트 1002)
- Django 애플리케이션 컨테이너 빌드 및 시작 (포트 1000)
- 자동으로 마이그레이션 실행

### 2. 백그라운드에서 실행

```bash
docker-compose up -d
```

### 3. 로그 확인

```bash
# 모든 서비스 로그
docker-compose logs -f

# 특정 서비스 로그
docker-compose logs -f django
docker-compose logs -f db1
docker-compose logs -f db2
```

### 4. 슈퍼유저 생성

```bash
docker-compose exec django python manage.py createsuperuser
```

### 5. 더미 데이터 생성

```bash
# secondary 데이터베이스에 더미 데이터 생성
docker-compose exec django python manage.py seed_data

# 옵션 지정
docker-compose exec django python manage.py seed_data --libraries=10 --authors-per-library=5 --books-per-author=3
```

### 6. Django Shell 접속

```bash
docker-compose exec django python manage.py shell
```

### 7. 컨테이너 중지

```bash
docker-compose down
```

### 8. 컨테이너 중지 및 볼륨 삭제 (데이터 초기화)

```bash
docker-compose down -v
```

## 서비스 접속 정보

- **Django 애플리케이션**: http://localhost:1000
- **Django Admin**: http://localhost:1000/admin
- **PostgreSQL DB1**: localhost:1001
- **PostgreSQL DB2**: localhost:1002

## 데이터베이스 직접 접속

### DB1에 접속

```bash
docker-compose exec db1 psql -U postgres -d django_db1
```

### DB2에 접속

```bash
docker-compose exec db2 psql -U postgres -d django_db2
```

## 개발 환경 설정

### 코드 수정 시 자동 재시작

Docker Compose 설정에서 볼륨 마운트(`- .:/app`)를 사용하므로, 
로컬에서 코드를 수정하면 Django의 auto-reload 기능으로 자동으로 재시작됩니다.

### 마이그레이션 추가 생성

```bash
docker-compose exec django python manage.py makemigrations
```

### 마이그레이션 실행

```bash
# default 데이터베이스
docker-compose exec django python manage.py migrate

# secondary 데이터베이스
docker-compose exec django python manage.py migrate --database=secondary
```

## 문제 해결

### 컨테이너 재빌드

```bash
docker-compose build --no-cache
docker-compose up
```

### 특정 서비스만 재시작

```bash
docker-compose restart django
```

### 컨테이너 내부 접속

```bash
docker-compose exec django bash
```

## 포트 변경

다른 포트를 사용하려면 `docker-compose.yml` 파일을 수정하세요:

```yaml
services:
  db1:
    ports:
      - "원하는포트:5432"  # 예: "5433:5432"
  
  db2:
    ports:
      - "원하는포트:5432"  # 예: "5434:5432"
  
  django:
    ports:
      - "원하는포트:8000"  # 예: "8001:8000"
```

## 프로덕션 배포

프로덕션 환경에서는:
1. `DEBUG = False` 설정
2. `SECRET_KEY` 환경 변수로 설정
3. `ALLOWED_HOSTS` 설정
4. Gunicorn 또는 uWSGI 사용
5. Nginx 리버스 프록시 추가
6. 데이터베이스 비밀번호 변경

예시 프로덕션 command:

```yaml
command: gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

