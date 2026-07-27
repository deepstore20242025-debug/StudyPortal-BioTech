from extensions import db
from models import Answer, Chemical, Equipment, Question, Quiz, User, Video


def seed_database() -> None:
    if not User.query.filter_by(email="admin@studyportal.local").first():
        admin = User(name="Quản trị viên", email="admin@studyportal.local", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)

    if Chemical.query.count() == 0:
        db.session.add_all([
            Chemical(name="Ethanol", formula="C₂H₆O", cas="64-17-5", molecular_weight=46.07,
                     properties="Chất lỏng không màu, dễ bay hơi, tan hoàn toàn trong nước.",
                     safety="Dễ cháy. Tránh nguồn nhiệt, tia lửa và tiếp xúc kéo dài.",
                     storage="Bảo quản kín, nơi mát, thông gió tốt.",
                     applications="Dung môi, sát khuẩn, chiết xuất sinh học."),
            Chemical(name="Natri clorua", formula="NaCl", cas="7647-14-5", molecular_weight=58.44,
                     properties="Tinh thể trắng, tan tốt trong nước.",
                     safety="Nguy cơ thấp trong điều kiện sử dụng thông thường.",
                     storage="Nơi khô ráo, kín, tránh ẩm.",
                     applications="Pha dung dịch sinh lý, đệm và môi trường nuôi cấy."),
        ])

    if Equipment.query.count() == 0:
        db.session.add_all([
            Equipment(name="Máy ly tâm", principle="Tách các thành phần dựa trên lực ly tâm và sự khác biệt khối lượng riêng.",
                      usage="Thu tế bào, kết tủa DNA/RNA, phân tách huyền phù.",
                      specifications="Tốc độ 500–15.000 rpm; rotor góc cố định hoặc văng.",
                      instructions="Cân bằng ống đối xứng, khóa nắp, chọn tốc độ và thời gian phù hợp.",
                      safety="Không mở nắp khi rotor đang quay; kiểm tra ống nứt trước khi chạy."),
            Equipment(name="Micropipette", principle="Piston tạo chênh lệch áp suất để hút và nhả thể tích nhỏ.",
                      usage="Định lượng chính xác dung dịch trong thí nghiệm sinh học phân tử.",
                      specifications="Các dải P10, P20, P200, P1000.",
                      instructions="Chọn đúng dải, gắn tip, hút ở nấc một và nhả đến nấc hai.",
                      safety="Không đặt nằm khi đang chứa dung dịch; không vượt dải thể tích."),
        ])

    if Video.query.count() == 0:
        db.session.add(Video(title="Giới thiệu Công nghệ Sinh học", source_type="youtube",
                             source="https://www.youtube.com/embed/1a8pI65emDE", category="Nhập môn", duration=420))

    if Quiz.query.count() == 0:
        quiz = Quiz(title="Kiểm tra kiến thức Sinh học cơ bản", description="Bài kiểm tra mẫu được tạo tự động.")
        q1 = Question(prompt="Đơn vị cơ bản của sự sống là gì?", question_type="mcq", explanation="Tế bào là đơn vị cấu trúc và chức năng cơ bản của sự sống.")
        q1.answers = [Answer(content="Mô", is_correct=False), Answer(content="Tế bào", is_correct=True), Answer(content="Cơ quan", is_correct=False), Answer(content="Phân tử", is_correct=False)]
        q2 = Question(prompt="DNA thường tồn tại dưới dạng xoắn kép.", question_type="true_false", explanation="Mô hình Watson–Crick mô tả DNA dạng xoắn kép.")
        q2.answers = [Answer(content="Đúng", is_correct=True), Answer(content="Sai", is_correct=False)]
        quiz.questions = [q1, q2]
        db.session.add(quiz)

    db.session.commit()
