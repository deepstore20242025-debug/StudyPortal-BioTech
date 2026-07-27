# StudyPortal BioTech

Website học tập hiện đại dành cho sinh viên Công nghệ Sinh học, xây dựng bằng Flask, SQLite và Bootstrap 5.

## Chức năng

- Trang chủ, thống kê và truy cập nhanh.
- Cẩm nang PDF tự quét thư mục `documents/`, đọc bằng PDF.js, zoom, đánh dấu, ghi chú, toàn màn hình.
- Video MP4/YouTube/Vimeo, lưu vị trí xem MP4 trên trình duyệt.
- AI Chatbot hỗ trợ OpenAI hoặc Gemini, Markdown, code highlight và upload tệp.
- Bài kiểm tra, chấm điểm, đáp án, giải thích, biểu đồ kết quả và lịch sử.
- Kho tải tài liệu; tra cứu hóa chất và thiết bị.
- Admin dashboard, upload tài liệu, thống kê và sao lưu SQLite.
- Đăng nhập, CSRF, hash mật khẩu, giới hạn upload, tên file an toàn và ORM chống SQL injection.
- Light/Dark mode, responsive desktop/mobile.

## Cài đặt

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Mở `http://127.0.0.1:5000`.

## Tài khoản Admin mặc định

- Email: `admin@studyportal.local`
- Mật khẩu: `Admin@123`

Hãy đổi mật khẩu và `SECRET_KEY` trước khi triển khai thật.

## Cấu hình AI

Thiết lập biến môi trường:

```bash
# OpenAI
set OPENAI_API_KEY=your_key       # Windows CMD
export OPENAI_API_KEY=your_key    # macOS/Linux
set AI_PROVIDER=openai

# Gemini
set GEMINI_API_KEY=your_key
set AI_PROVIDER=gemini
```

Bạn cũng có thể sửa giá trị mặc định trong `config.py`, nhưng không nên commit API Key lên Git.

## Thêm dữ liệu

- Chép PDF/Word/Excel/PPT/ZIP vào `documents/` rồi khởi động lại để hệ thống tự quét.
- Chép MP4 vào `videos/` rồi khởi động lại.
- Hóa chất, thiết bị, video ngoài và câu hỏi có thể thêm bằng SQLAlchemy hoặc mở rộng dashboard.

## Kiểm thử

```bash
pytest
```

## Lưu ý triển khai

Chế độ `debug=True` chỉ dành cho phát triển. Khi chạy production, dùng Gunicorn/Waitress, HTTPS, secret key mạnh, reverse proxy, quét virus file upload và cơ sở dữ liệu PostgreSQL nếu có nhiều người dùng đồng thời.
