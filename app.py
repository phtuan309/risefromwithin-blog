from datetime import datetime
from flask import Flask, render_template, abort
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# --- Cấu hình SQLite ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'blog.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Model bài viết ---
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    summary = db.Column(db.String(500))
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# --- Trang chủ ---
@app.route('/')
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)
# --- Trang danh mục ---
@app.route('/danh-muc/<category>')
def category_page(category):
    posts = Post.query.filter_by(category=category).order_by(Post.created_at.desc()).all()
    if not posts:
        title = f"Chưa có bài nào trong mục: {category}"
    else:
        title = f"Bài viết về {category}"
    return render_template('category.html', posts=posts, category=category, title=title)

# --- Trang chi tiết bài ---
@app.route('/bai-viet/<slug>')
def post_detail(slug):
    post = Post.query.filter_by(slug=slug).first()
    if not post:
        abort(404)
    return render_template('post_detail.html', post=post)

# --- Lệnh tạo database và bài mẫu ---
@app.cli.command('init-db')
def init_db():
    db.drop_all()
    db.create_all()

    sample_posts = [
        Post(
            title="Măng Đen 2 ngày 1 đêm: Lịch trình nhẹ nhàng",
            slug="mang-den-2-ngay-1-dem",
            category="du-lich",
            summary="Kinh nghiệm đi Măng Đen nhẹ nhàng dành cho người thích chill.",
            content="""
            <p>Nếu anh đi từ Đà Nẵng thì hành trình này khá dễ và rất đáng thử...</p>
            <p>Ở bài viết này là gợi ý lịch trình, chỗ ăn uống và một vài lưu ý nhỏ.</p>
            """
        ),
        Post(
            title="Gà biển (Cá nóc mít) kho nghệ – món nhậu đưa cơm",
            slug="ga-bien-kho-nghe",
            category="am-thuc",
            summary="Công thức gà biển kho nghệ đơn giản, chuẩn vị miền Trung.",
            content="""
            <p>Món gà biển kho nghệ này ăn với cơm cũng ngon mà nhậu cũng đã...</p>
            """
        ),
        Post(
            title="Em Đi – Tuấn Ngọc (Cover)",
            slug="em-di-tuan-ngoc",
            category="am-nhac",
            summary="Bản cover ca khúc Em Đi của Tuấn Ngọc – giai điệu trữ tình, buồn nhẹ, rất hợp nghe trong những ngày mưa.",
            content="""
            <p>“Em Đi” là một trong những bản tình ca sâu lắng nhất gắn liền với giọng hát Tuấn Ngọc.</p>
            <p>Anh cover bài này theo phong cách mộc – chỉ guitar và giọng hát, giữ đúng màu trữ tình nhưng thêm chút lãng đãng của những ngày mưa.</p>
            <p>Câu hát “Em đi rồi còn đâu…” khi hòa vào tiếng mưa nghe càng man mác buồn, như một câu chuyện kể chậm rãi và chân thành.</p>
            <p>Bản cover này dành cho những ai từng có một ngày mưa dài, từng nhớ một người rất lâu, hoặc chỉ đơn giản là thích ngồi một mình, bật nhạc nhỏ và để ký ức tự trôi về phía cũ.</p>
            """
        ),
    ]

    db.session.add_all(sample_posts)
    db.session.commit()
    print("✅ Đã khởi tạo database và thêm các bài viết mẫu (có cả Em Đi – Tuấn Ngọc).")


if __name__ == '__main__':
    app.run(debug=True)
