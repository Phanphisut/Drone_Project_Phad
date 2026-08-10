from hula_commander import HulaDrone
import time

# =================================================================
# 1. ประกาศตัวแปรเชื่อมต่อโดรน
# 💡 เปลี่ยน simulation=False เมื่อต้องการต่อ Wi-Fi และบินโดรนจริง
# =================================================================
drone = HulaDrone(time_limit=120, simulation=True)

# 2. นำเครื่องขึ้นบิน
drone.takeoff()

# 3. กำหนดแผนการบิน (Routing Logic & Optimization)
# พิกัด (X, Y) แบบ Grid 6x6
targets = [
    (1, 0),  # บินไปข้างหน้า 1 ช่อง
    (1, 1),  # เลี้ยวขวา 1 ช่อง
    (0, 1),  # บินถอยหลัง 1 ช่อง
    (0, 0)   # บินกลับฐาน
]

for target in targets:
    # เช็คเงื่อนไขงบประมาณเวลา (Resource Management)
    time_left = drone.get_remaining_time()
    if time_left < 20:
        print(f"เวลาเหลือเพียง {int(time_left)} วินาที ระบบสั่งยกเลิกภารกิจและกลับฐานทันที!")
        drone.fly_to_grid(0, 0)
        break
        
    x, y = target
    drone.fly_to_grid(x, y)
    
    # สั่งให้ AI ตรวจจับวัตถุเมื่อถึงพิกัดเป้าหมาย
    drone.scan_area()
    time.sleep(1) # หยุดนิ่งเพื่อให้กล้องโฟกัสภาพชัดเจน

# 4. จบภารกิจและลงจอด
drone.land()