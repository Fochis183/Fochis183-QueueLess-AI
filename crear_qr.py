import qrcode

url = "http://192.168.100.176:5000"

img = qrcode.make(url)
img.save("static/queueless_qr.png")

print("QR generado correctamente")