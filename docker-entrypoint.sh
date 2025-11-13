#!/bin/bash

# 데이터베이스가 준비될 때까지 대기
echo "Waiting for databases..."

# DB1 대기
until pg_isready -h db1 -p 5432 -U postgres; do
  echo "Waiting for db1..."
  sleep 2
done

# DB2 대기
until pg_isready -h db2 -p 5432 -U postgres; do
  echo "Waiting for db2..."
  sleep 2
done

echo "Databases are ready!"

# 마이그레이션 실행
echo "Running migrations for default database..."
python manage.py migrate

echo "Running migrations for secondary database..."
python manage.py migrate --database=secondary

# 슈퍼유저 생성 (선택사항)
# python manage.py createsuperuser --noinput

# Django 서버 실행
echo "Starting Django server..."
exec "$@"

