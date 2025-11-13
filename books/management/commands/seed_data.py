from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Library, Author, Book
from datetime import date, timedelta
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'DB에 더미 데이터를 생성합니다. --database 옵션으로 데이터베이스를 지정할 수 있습니다.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--database',
            type=str,
            default='secondary',
            help='데이터를 생성할 데이터베이스 (default 또는 secondary, Router 설정에 따라 books는 secondary가 기본)',
        )
        parser.add_argument(
            '--libraries',
            type=int,
            default=5,
            help='생성할 도서관 수',
        )
        parser.add_argument(
            '--authors-per-library',
            type=int,
            default=3,
            help='도서관당 생성할 저자 수',
        )
        parser.add_argument(
            '--books-per-author',
            type=int,
            default=4,
            help='저자당 생성할 도서 수',
        )

    def handle(self, *args, **options):
        database = options['database']
        num_libraries = options['libraries']
        num_authors_per_library = options['authors_per_library']
        num_books_per_author = options['books_per_author']

        self.stdout.write(f'\n{database} 데이터베이스에 더미 데이터를 생성합니다...\n')

        # 기존 데이터 확인
        existing_libraries = Library.objects.using(database).count()
        existing_authors = Author.objects.using(database).count()
        existing_books = Book.objects.using(database).count()

        self.stdout.write(f'현재 데이터: 도서관 {existing_libraries}개, 저자 {existing_authors}명, 도서 {existing_books}권')

        with transaction.atomic(using=database):
            # 도서관 생성
            libraries = self.create_libraries(database, num_libraries)
            self.stdout.write(self.style.SUCCESS(f'✓ 도서관 {len(libraries)}개 생성 완료'))

            # 저자 생성
            authors = self.create_authors(database, libraries, num_authors_per_library)
            self.stdout.write(self.style.SUCCESS(f'✓ 저자 {len(authors)}명 생성 완료'))

            # 도서 생성
            books = self.create_books(database, authors, num_books_per_author)
            self.stdout.write(self.style.SUCCESS(f'✓ 도서 {len(books)}권 생성 완료'))

        # 최종 카운트
        total_libraries = Library.objects.using(database).count()
        total_authors = Author.objects.using(database).count()
        total_books = Book.objects.using(database).count()

        self.stdout.write(self.style.SUCCESS(
            f'\n데이터 생성 완료!'
            f'\n총 데이터: 도서관 {total_libraries}개, 저자 {total_authors}명, 도서 {total_books}권\n'
        ))

    def create_libraries(self, database, count):
        """도서관 더미 데이터 생성"""
        library_names = [
            '중앙도서관', '시립도서관', '국립도서관', '구립도서관', '대학도서관',
            '어린이도서관', '디지털도서관', '과학도서관', '예술도서관', '역사도서관',
            '문화도서관', '평생교육도서관', '청소년도서관', '공공도서관', '전문도서관',
        ]
        
        districts = [
            '강남구', '서초구', '송파구', '강동구', '마포구',
            '종로구', '중구', '용산구', '성동구', '광진구',
            '동대문구', '중랑구', '성북구', '강북구', '도봉구',
        ]

        libraries = []
        for i in range(count):
            library = Library(
                name=f'{random.choice(districts)} {random.choice(library_names)} {i+1}호점',
                address=f'서울시 {random.choice(districts)} {random.randint(1, 999)}번길 {random.randint(1, 100)}',
                phone=f'02-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}',
                established_date=date(
                    random.randint(1990, 2023),
                    random.randint(1, 12),
                    random.randint(1, 28)
                )
            )
            library.save(using=database)
            libraries.append(library)

        return libraries

    def create_authors(self, database, libraries, count_per_library):
        """저자 더미 데이터 생성"""
        last_names = ['김', '이', '박', '최', '정', '강', '조', '윤', '장', '임', '한', '오', '서', '신', '권']
        first_names = ['민준', '서연', '예준', '하은', '도윤', '서윤', '시우', '지우', '수아', '지안', '주원', '지호', '수빈', '현우', '지훈']
        
        nationalities = ['한국', '미국', '영국', '일본', '중국', '프랑스', '독일', '이탈리아', '스페인', '캐나다']
        
        biographies = [
            '다수의 베스트셀러를 집필한 작가입니다.',
            '문학상을 여러 차례 수상한 저명한 작가입니다.',
            '20년 경력의 전문 작가입니다.',
            '대학에서 문학을 강의하며 집필 활동을 하고 있습니다.',
            '젊은 세대에게 인기 있는 신예 작가입니다.',
            '장편소설과 에세이를 주로 집필합니다.',
            '역사 소설 전문 작가입니다.',
            '판타지 장르의 대표 작가입니다.',
        ]

        authors = []
        for library in libraries:
            for i in range(count_per_library):
                author = Author(
                    name=f'{random.choice(last_names)}{random.choice(first_names)}',
                    birth_date=date(
                        random.randint(1950, 2000),
                        random.randint(1, 12),
                        random.randint(1, 28)
                    ),
                    nationality=random.choice(nationalities),
                    biography=random.choice(biographies),
                    library=library
                )
                author.save(using=database)
                authors.append(author)

        return authors

    def create_books(self, database, authors, count_per_author):
        """도서 더미 데이터 생성"""
        book_titles_prefix = [
            '위대한', '환상의', '마지막', '새로운', '잃어버린', '빛나는', '영원한',
            '숨겨진', '찬란한', '고요한', '거대한', '작은', '푸른', '붉은', '어두운'
        ]
        
        book_titles_suffix = [
            '여행', '모험', '이야기', '전설', '기록', '시간', '세계', '왕국',
            '비밀', '약속', '꿈', '희망', '기억', '도전', '발견'
        ]

        descriptions = [
            '독자들의 마음을 사로잡은 감동적인 이야기입니다.',
            '현실과 환상이 교차하는 독특한 세계관을 담았습니다.',
            '인간 본성에 대한 깊이 있는 통찰을 제공합니다.',
            '흥미진진한 전개로 끝까지 손에서 놓을 수 없는 책입니다.',
            '시대를 초월한 고전으로 평가받는 작품입니다.',
            '청소년과 성인 모두에게 사랑받는 베스트셀러입니다.',
        ]

        books = []
        for author in authors:
            for i in range(count_per_author):
                # ISBN-13 형식 생성 (978 + 10자리 숫자)
                isbn = f'978{random.randint(1000000000, 9999999999)}'
                
                book = Book(
                    title=f'{random.choice(book_titles_prefix)} {random.choice(book_titles_suffix)} {i+1}',
                    isbn=isbn,
                    published_date=date.today() - timedelta(days=random.randint(1, 3650)),
                    price=Decimal(random.randint(10000, 50000)),
                    pages=random.randint(150, 800),
                    description=random.choice(descriptions),
                    author=author
                )
                book.save(using=database)
                books.append(book)

        return books

