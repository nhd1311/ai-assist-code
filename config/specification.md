# Đặc tả Hệ thống — System Specification

## 1. Tổng quan
Hệ thống quản lý người dùng với đăng ký, đăng nhập, phân quyền và quản lý tài khoản.

## 2. Yêu cầu chức năng

### 2.1 Xác thực (Authentication)
- Đăng ký tài khoản với email + mật khẩu
- Mật khẩu: tối thiểu 8 ký tự, gồm chữ hoa, chữ thường và số
- Đăng nhập bằng email/mật khẩu
- JWT token (24h) + refresh token (30 ngày)

### 2.2 Quản lý người dùng
- Admin: xem danh sách, kích hoạt/vô hiệu hóa tài khoản
- User: cập nhật thông tin cá nhân, đổi mật khẩu

### 2.3 Phân quyền
- 3 vai trò: `admin`, `moderator`, `user`
- Admin: full access
- Moderator: xem nhưng không sửa/xóa
- User: chỉ truy cập tài khoản của mình

### 2.4 API Endpoints
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh`
- `GET /api/users` (admin only)
- `GET /api/users/{id}`
- `PUT /api/users/{id}`
- `DELETE /api/users/{id}` (admin only)

## 3. Yêu cầu phi chức năng
- API response < 500ms (100 concurrent users)
- Password hash: bcrypt
- Rate limiting: 5 failed login / 15 min
- CORS cấu hình chặt
- Input validation trên tất cả endpoints
- Không log sensitive data
- Email phải unique
- Không xóa admin cuối cùng
- Token bị thu hồi khi đổi mật khẩu
