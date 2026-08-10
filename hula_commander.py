import cv2
import pyhula
from ultralytics import YOLO
from flask import Flask, Response
import threading
import time

app = Flask(__name__)
global_frame = None

def capture_drone_feed():
    """ฟังก์ชันสำหรับดึงภาพจากโดรนและรัน AI อยู่เบื้องหลังตลอดเวลา"""
    global global_frame
    
    print("Connecting to Drone...")
    api = pyhula.UserApi()
    api.connect()
    
    # เปิดสตรีมวิดีโอจากโดรน
    api.Plane_cmd_swith_rtp(0)
    time.sleep(1)
    
    print("Loading AI Model...")
    model = YOLO('yolov8n.pt')
    
    while True:
        # ดึงภาพเฟรมล่าสุดจากโดรน
        frame = api.get_image_array()
        
        if frame is not None:
            # รัน AI ตรวจจับวัตถุ
            results = model.predict(frame, conf=0.45, verbose=False)[0]
            
            # วาดกรอบและใส่ชื่อวัตถุ
            for box in results.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                name = model.names[int(box.cls[0])]
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, name, (x1, max(20, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # แปลงภาพที่วาดกรอบแล้วเป็นไฟล์ JPEG แบบ Bytes
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                global_frame = buffer.tobytes()
                
        time.sleep(0.05) # หน่วงเวลาเล็กน้อยเพื่อลดภาระ CPU

# --- API สำหรับให้ LabVIEW ดึงภาพนิ่งทีละเฟรม ---
@app.route('/snapshot')
def snapshot():
    global global_frame
    if global_frame is not None:
        # ส่งภาพ JPEG กลับไปให้ LabVIEW
        return Response(global_frame, mimetype='image/jpeg')
    return "No Image", 404

# --- API สำหรับดูผ่าน Web Browser เป็นวิดีโอ (ตัวแถม) ---
def generate_video():
    global global_frame
    while True:
        if global_frame is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + global_frame + b'\r\n')
        time.sleep(0.05)

@app.route('/video')
def video_feed():
    return Response(generate_video(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # 1. แยก Thread ให้กล้องโดรนทำงานเบื้องหลังโดยไม่บล็อกการทำงานของเซิร์ฟเวอร์
    t = threading.Thread(target=capture_drone_feed, daemon=True)
    t.start()
    
    # 2. เปิด Web Server ทิ้งไว้ที่พอร์ต 5000
    print("Server running! LabVIEW can connect to http://127.0.0.1:5000/snapshot")
    app.run(host='0.0.0.0', port=5000, threaded=True)