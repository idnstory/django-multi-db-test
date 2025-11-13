"""
Database Router for Multi-Database Setup

이 라우터는 특정 앱의 모델이 어떤 데이터베이스를 사용할지 자동으로 결정합니다.
"""


class BooksRouter:
    """
    books 앱의 모든 모델을 secondary 데이터베이스로 라우팅합니다.
    """
    
    route_app_labels = {'books'}  # 라우팅할 앱 레이블
    
    def db_for_read(self, model, **hints):
        """
        읽기 작업에 사용할 데이터베이스를 결정합니다.
        """
        if model._meta.app_label in self.route_app_labels:
            return 'secondary'
        return None
    
    def db_for_write(self, model, **hints):
        """
        쓰기 작업에 사용할 데이터베이스를 결정합니다.
        """
        if model._meta.app_label in self.route_app_labels:
            return 'secondary'
        return None
    
    def allow_relation(self, obj1, obj2, **hints):
        """
        두 객체 간의 관계를 허용할지 결정합니다.
        같은 데이터베이스에 있는 객체만 관계를 허용합니다.
        """
        if (
            obj1._meta.app_label in self.route_app_labels or
            obj2._meta.app_label in self.route_app_labels
        ):
            return True
        return None
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        마이그레이션을 허용할지 결정합니다.
        books 앱은 secondary DB에만 마이그레이션합니다.
        """
        if app_label in self.route_app_labels:
            return db == 'secondary'
        return None


class DefaultRouter:
    """
    그 외 모든 앱(django.contrib 등)을 default 데이터베이스로 라우팅합니다.
    """
    
    def db_for_read(self, model, **hints):
        """
        books 앱이 아닌 경우 default DB 사용
        """
        if model._meta.app_label not in BooksRouter.route_app_labels:
            return 'default'
        return None
    
    def db_for_write(self, model, **hints):
        """
        books 앱이 아닌 경우 default DB 사용
        """
        if model._meta.app_label not in BooksRouter.route_app_labels:
            return 'default'
        return None
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        books 앱이 아닌 경우 default DB에만 마이그레이션
        """
        if app_label not in BooksRouter.route_app_labels:
            return db == 'default'
        return None


