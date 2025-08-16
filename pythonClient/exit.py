import cv2
import requests
import os
import qrcode
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from plate_utils import detect_plate
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = "http://localhost:3000"
UPI_ID = os.getenv("UPI_ID")
PAYEE_NAME = os.getenv("PAYEE_NAME")
image_path = "test_images/image.png"
frame = cv2.imread(image_path)

if frame is None:
    print(f"❌ Could not read image: {image_path}")
    exit()

plate_text, plate_img = detect_plate(frame)

if not plate_text:
    print("❌ License plate not detected.")
    exit()

print(f"✅ Detected Plate at Exit: {plate_text}")

try:
    res = requests.post(f"{BACKEND_URL}/api/exit", json={"plate": plate_text})

    if res.status_code != 200:
        print(f"❌ Server returned error: {res.text}")
        exit()

    result = res.json()
    print("\n🚗 Exit Details:")
    print(f"Plate Number   : {result['plate']}")
    print(f"Entry Time     : {result['entryTime']}")
    print(f"Exit Time      : {result['exitTime']}")
    print(f"Duration (hrs) : {result['durationHours']}")
    print(f"Amount to Pay  : ₹{result['amount']}")

    # --- GUI ---
    def show_qr():
        upi_url = f"upi://pay?pa={UPI_ID}&pn={PAYEE_NAME}&am={result['amount']}&cu=INR"
        qr_img = qrcode.make(upi_url)
        qr_img.save("payment_qr.png")

        qr_window = tk.Toplevel(root)
        qr_window.title("Scan to Pay")
        qr_window.geometry("300x350")

        img = Image.open("payment_qr.png")
        img = img.resize((250, 250))
        img_tk = ImageTk.PhotoImage(img)

        label = tk.Label(qr_window, image=img_tk)
        label.image = img_tk
        label.pack(pady=10)

        tk.Label(qr_window, text="Scan this QR to Pay").pack()

        def payment_done():
            messagebox.showinfo("Payment", "✅ Payment Successful!")
            # Remove record from DB
            try:
                del_res = requests.delete(f"{BACKEND_URL}/api/remove", json={"plate": plate_text})
                if del_res.status_code == 200:
                    messagebox.showinfo("Database", "Record removed from database.")
                    qr_window.destroy()
                    root.destroy()
                else:
                    messagebox.showerror("Database", "Failed to remove record.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(qr_window, text="I Have Paid", command=payment_done).pack(pady=10)

    root = tk.Tk()
    root.title("Parking Exit Details")
    root.geometry("400x300")

    tk.Label(root, text=f"Plate Number: {result['plate']}").pack(pady=5)
    tk.Label(root, text=f"Entry Time: {result['entryTime']}").pack(pady=5)
    tk.Label(root, text=f"Exit Time: {result['exitTime']}").pack(pady=5)
    tk.Label(root, text=f"Duration (hrs): {result['durationHours']}").pack(pady=5)
    tk.Label(root, text=f"Amount to Pay: ₹{result['amount']}").pack(pady=5)

    tk.Button(root, text="Pay Now", command=show_qr, bg="green", fg="white").pack(pady=20)

    root.mainloop()

except requests.exceptions.RequestException as e:
    print(f"❌ Failed to send request to backend: {e}")
