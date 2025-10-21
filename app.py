from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId
from bson.errors import InvalidId

app = Flask(__name__)

# --------------------------------
# 1️⃣ Kết nối MongoDB local
# --------------------------------
client = MongoClient("mongodb://localhost:27017/")
db = client["sample_airbnb"]
collection = db["listingsAndReviews"]

# --------------------------------
# 2️⃣ Trang chủ: Danh sách phòng
# --------------------------------
@app.route('/')
def index():
    rooms = collection.find({}, {
        "name": 1,
        "room_type": 1,
        "price": 1,
        "beds": 1,
        "review_scores.review_scores_rating": 1
    }).limit(10)
    return render_template('index.html', rooms=rooms, title="Danh sách phòng")

# --------------------------------
# 3️⃣ Thêm phòng mới
# --------------------------------
@app.route('/add', methods=['GET', 'POST'])
def add_room():
    if request.method == 'POST':
        name = request.form['name']
        room_type = request.form['room_type']
        price = float(request.form['price'])
        beds = int(request.form['beds'])
        review_score = int(request.form['review_score'])

        collection.insert_one({
            "name": name,
            "room_type": room_type,
            "price": price,
            "beds": beds,
            "review_scores": {"review_scores_rating": review_score}
        })
        return redirect(url_for('index'))

    return render_template('add.html', title="Thêm phòng")

# --------------------------------
# 4️⃣ Sửa thông tin phòng
# --------------------------------
@app.route('/edit/<id>', methods=['GET', 'POST'])
def edit_room(id):
    try:
        query = {"_id": ObjectId(id)}
    except InvalidId:
        query = {"_id": id}

    room = collection.find_one(query)

    if not room:
        return "Không tìm thấy phòng", 404

    if request.method == 'POST':
        updated_data = {
            "name": request.form['name'],
            "room_type": request.form['room_type'],
            "price": float(request.form['price']),
            "beds": int(request.form['beds']),
            "review_scores.review_scores_rating": int(request.form['review_score'])
        }
        collection.update_one(query, {"$set": updated_data})
        return redirect(url_for('index'))

    return render_template('edit.html', room=room, title="Chỉnh sửa phòng")

# --------------------------------
# 5️⃣ Xóa phòng
# --------------------------------
@app.route('/delete/<id>')
def delete_room(id):
    try:
        query = {"_id": ObjectId(id)}
    except InvalidId:
        query = {"_id": id}

    collection.delete_one(query)
    return redirect(url_for('index'))

# --------------------------------
# 6️⃣ Aggregation: Top 5 phòng đánh giá cao nhất
# --------------------------------
@app.route('/top-rated')
def top_rated():
    pipeline = [
        {"$match": {"review_scores.review_scores_rating": {"$exists": True}}},
        {"$sort": {"review_scores.review_scores_rating": -1}},
        {"$limit": 5},
        {"$project": {
            "name": 1,
            "price": 1,
            "room_type": 1,
            "beds": 1,
            "review_scores.review_scores_rating": 1
        }}
    ]
    top_rooms = list(collection.aggregate(pipeline))
    return render_template('index.html', rooms=top_rooms, title="Top 5 phòng được đánh giá cao")

# --------------------------------
# 7️⃣ Chạy ứng dụng Flask
# --------------------------------
if __name__ == '__main__':
    app.run(debug=True)
