from flask import Flask, render_template, jsonify, request
from datetime import datetime

app = Flask(__name__)

# Gerçek zamanlı güncellenecek veri havuzumuz
data_store = {
    "rules": [
        "1. Saha ziyaretlerinde Kale Alarm kimlik kartı takılmalıdır.",
        "2. Her saat başı konum paylaşımı zorunludur.",
        "3. Günlük rut planına sadık kalınmalıdır."
    ],
    "users": [
        {"id": 1, "name": "Ahmet Yılmaz (Örnek)", "lat": 38.4237, "lng": 27.1428, "last_updated": "15:00"},
        {"id": 2, "name": "Mehmet Demir (Örnek)", "lat": 38.4612, "lng": 27.2161, "last_updated": "15:15"}
    ],
    "goals": [
        {"id": "abone", "title": "Haftalık Yeni Abone Hedefi", "target": 10, "current": 6},
        {"id": "rut", "title": "Günlük Rut Kontrolü", "target": 5, "current": 3}
    ]
}

@app.route('/')
def dashboard():
    return render_template('dashboard.html', data=data_store)

# 📍 Saha çalışanından gelen canlı konumu alan API kapısı
@app.route('/api/share_location', methods=['POST'])
def share_location():
    req_data = request.get_json()
    name = req_data.get('name', 'Saha Personeli')
    lat = float(req_data.get('lat'))
    lng = float(req_data.get('lng'))
    now = datetime.now().strftime("%H:%M")

    # Kullanıcı listede var mı kontrol et, varsa güncelle yoksa ekle
    user_found = False
    for user in data_store['users']:
        if user['name'] == name:
            user['lat'] = lat
            user['lng'] = lng
            user['last_updated'] = now
            user_found = True
            break
            
    if not user_found:
        data_store['users'].append({
            "id": len(data_store['users']) + 1,
            "name": name,
            "lat": lat,
            "lng": lng,
            "last_updated": now
        })

    return jsonify({"status": "success", "message": "Konum başarıyla güncellendi!"})

# 🎯 Saha çalışanından gelen hedef ilerlemesini alan API kapısı
@app.route('/api/update_goal', methods=['POST'])
def update_goal():
    req_data = request.get_json()
    goal_id = req_data.get('goal_id')
    amount = int(req_data.get('amount', 1))

    for goal in data_store['goals']:
        if goal['id'] == goal_id:
            goal['current'] = min(goal['target'], goal['current'] + amount) # Hedefi aşmasın
            return jsonify({"status": "success", "new_current": goal['current']})

    return jsonify({"status": "error", "message": "Hedef bulunamadı"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)