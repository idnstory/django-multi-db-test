from django.db import models


class Library(models.Model):
    """도서관 모델"""
    name = models.CharField(max_length=200, verbose_name="도서관명")
    address = models.TextField(verbose_name="주소")
    phone = models.CharField(max_length=20, verbose_name="전화번호")
    established_date = models.DateField(verbose_name="설립일")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    class Meta:
        db_table = "library"
        verbose_name = "도서관"
        verbose_name_plural = "도서관"

    def __str__(self):
        return self.name


class Author(models.Model):
    """저자 모델"""
    name = models.CharField(max_length=100, verbose_name="저자명")
    birth_date = models.DateField(null=True, blank=True, verbose_name="생년월일")
    nationality = models.CharField(max_length=50, verbose_name="국적")
    biography = models.TextField(blank=True, verbose_name="약력")
    library = models.ForeignKey(
        Library,
        on_delete=models.CASCADE,
        related_name="authors",
        verbose_name="소속 도서관"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    class Meta:
        db_table = "author"
        verbose_name = "저자"
        verbose_name_plural = "저자"

    def __str__(self):
        return self.name


class Book(models.Model):
    """도서 모델"""
    title = models.CharField(max_length=200, verbose_name="도서명")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN")
    published_date = models.DateField(verbose_name="출판일")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="가격")
    pages = models.IntegerField(verbose_name="페이지 수")
    description = models.TextField(blank=True, verbose_name="설명")
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="books",
        verbose_name="저자"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    class Meta:
        db_table = "book"
        verbose_name = "도서"
        verbose_name_plural = "도서"

    def __str__(self):
        return self.title
