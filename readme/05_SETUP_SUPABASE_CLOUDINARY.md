# Supabase and Cloudinary Setup Notes

## Supabase
Use Supabase PostgreSQL as Django database.

Required package:
- psycopg or psycopg2-binary
- dj-database-url
- python-decouple or django-environ

Use connection string from Supabase dashboard > Connect.

For deployed apps, prefer Supabase pooler connection when needed.

## Cloudinary
Use Cloudinary for uploaded images.

Required package:
- cloudinary
- django-cloudinary-storage

Use Cloudinary credentials from environment variables.

Product images, avatar images, review images should go to Cloudinary.