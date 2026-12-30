import struct
i = 0
while i < len(data) - 1:
    if data[i] == 0xFF:
        marker = data[i+1]
        if marker == 0xD8:  # SOI
            i += 2; continue
        if marker == 0xD9:  # EOI
            break
        length = struct.unpack(">H", data[i+2:i+4])[0]
        print(f"Marker FF{marker:02X} at {i}, length {length}")
        i += 2 + length
    else:
        i += 1
Result: Only a standard JFIF APP0 segment was present. No EXIF (APP1), no comment
(FFFE), no custom application segments.
Check 4: Visual steganography (enhanced contrast)
We generated a gamma-corrected version of the image (γ = 0.3) to reveal any hidden
watermarks or text embedded at very low contrast:
import cv2, numpy as np
img = cv2.imread("send_money_get_flag.jpeg")
gamma = np.power(img / 255.0, 0.3) * 255
cv2.imwrite("gamma.png", gamma.astype(np.uint8))
