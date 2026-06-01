📜 Contract Chain - Hệ thống Quản lý Hợp đồng Phi tập trung
Contract Chain là một hệ thống quản trị và phê duyệt hợp đồng điện tử được xây dựng dựa trên sự kết hợp giữa Web truyền thống (Flask) và Công nghệ Blockchain (Ethereum Sepolia). Dự án nhằm mục đích tăng tính minh bạch, bảo mật và khả năng chống giả mạo cho các văn bản pháp lý quan trọng.

🚀 Các tính năng chính
Quản lý hợp đồng: Người dùng nộp hợp đồng, Admin duyệt hoặc từ chối.

Tính toàn vẹn dữ liệu: Sử dụng mã Hash (SHA-256) để đảm bảo nội dung hợp đồng không bị chỉnh sửa.

Xác thực phi tập trung: Mọi quyết định phê duyệt của Admin được lưu vết bằng mã giao dịch (TX Hash) trên mạng Blockchain Sepolia.

Phân quyền chặt chẽ: Tách biệt rõ ràng 3 vai trò: User (Người nộp), Admin (Người duyệt), và Viewer (Người xem).

🛠️ Công nghệ sử dụng
Backend: Python, Flask Framework.

Database: SQLite (quản lý người dùng và trạng thái hợp đồng).

Web3 Integration: ethers.js, MetaMask.

Blockchain: Ethereum (Sepolia Testnet).

Infrastructure: Alchemy (Node Provider), Cloudinary (tối ưu tài nguyên tĩnh).

⚙️ Hướng dẫn cài đặt
Để chạy dự án này trên máy local, hãy đảm bảo bạn đã cài đặt Python 3.x.

Clone repository:

Bash
git clone https://github.com/Tên_Tài_Khoản_Của_Bạn/Contract-Chain.git
cd Contract-Chain
Cài đặt môi trường ảo và thư viện:

Bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
Cấu hình môi trường:
Tạo file .env ở thư mục gốc và điền các thông tin sau (liên hệ người phát triển để lấy thông tin này):

Đoạn mã
CONTRACT_ADDRESS=0x...
ALCHEMY_API_KEY=...
SECRET_KEY=...
Khởi chạy ứng dụng:

Bash
python app.py
Sau đó truy cập: http://127.0.0.1:5000 trên trình duyệt.

🛡️ Cam kết bảo mật
Hệ thống sử dụng cơ chế chữ ký số thông qua ví MetaMask, đảm bảo chỉ người có thẩm quyền mới có thể thực thi các lệnh thay đổi trạng thái hợp đồng trên Blockchain.

Dự án được xây dựng bởi Đỗ Đức Hùng - Bài tập lớn chuyên ngành Công nghệ thông tin.
