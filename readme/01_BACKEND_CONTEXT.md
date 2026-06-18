# Buniadi Backend Context

Project: Buniadi single-store ecommerce backend  
Framework: Django  
Frontend later: Next.js / HTML first for backend testing  
Database: Supabase PostgreSQL  
Media storage: Cloudinary  
API/Serializer: Later  
Current strategy: Models + Admin + Services/Utils + HTML Views/Templates first

## Existing
- accounts app already created
- custom user model exists
- email based login
- OTP registration
- forgot password OTP
- user address system
- profile update

## Final Apps
- accounts
- core
- catalog
- inventory
- pricing
- cart
- wishlist
- orders
- payments
- shipping
- reviews
- notifications
- analytics

## Important Rules
- Guest checkout allowed
- Account optional for customer
- Admin login required
- ProductVariant is the sellable item
- Price must be calculated by backend
- Frontend price cannot be trusted
- Inventory must reserve stock before order confirm
- OrderItem must store snapshot data
- COD first, online payment later
- Shipping tracking manual first
- Reviews public only after approval
- Wishlist supports logged-in user and guest/session