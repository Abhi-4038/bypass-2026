import sys, cv2, zxingcpp
img = cv2.imread("send_money_get_flag.jpeg")
for r in zxingcpp.read_barcodes(img):
    print(r.format, "->", r.text)
Output:
2 / 10

QR Code -> upi://pay?pa=singh.make.me.richh@fam
Method B: OpenCV QRCodeDetector (cross-check)
import cv2
img = cv2.imread("send_money_get_flag.jpeg")
detector = cv2.QRCodeDetector()
data, _, _ = detector.detectAndDecode(img)
print("QR data:", data)
Output:
QR data: upi://pay?pa=singh.make.me.richh@fam
