# Project Name: Soneil Sparkfun
# Created By: Jeny Johnson & Josephin Varghese
# Created On: August 01, 2025
# Last Modified On: NOV 7 ,Changes on the read voltage , power cycle , Info /serial port

import tkinter as tk
from tkinter import messagebox
import serial
import serial.tools.list_ports 
import threading
import time
import json
import os
import logging
from datetime import datetime
from serial.tools.list_ports import comports
import subprocess
import shutil
import base64
import requests
import glob
import socket
from tkinter import ttk

ac_input = " "
ip_address=" "
read_voltage = " "
read_voltage_1 = " "
cal_voltage =" "
offset_voltage_check = " "
current_check =" "
url_check = " "
dumpcharge_check = " "
bbversion_check = " "
wifi_setup = " "
wifi_status1 = " "
wifi_status0 = " "
offline_mode_check = " "
info_check = " "
voltage_error = " "
config_data = ""
avr_log = " "
firmware_v = " "

TARGET_VID = 0x1A86
TARGET_PID = 0x7523


ESP_TARGET_VID = 0x10C4
ESP_TARGET_PID = 0xEA60





name_to_location = {
    "/dev/ttyICT_1": "1-1.2",
    "/dev/ttyICT_2": "1-1.1.4",
}


voltage_limits = {
'T101': (306.00, 375.00),'T102': (76.37, 93.35),'T103': (0.00, 0.50),'T104': (130.50, 169.50),'T105': (11.40,12.60),'T106': (3.14, 3.47),
'T107': (-12.60, -11.40), 'T108': (11.40, 12.60),'T109': (3.14, 3.6),'T110':(110,250)
}
# 'T104': (130.50, 159.50)
# voltage_limits = {
# 'T101': (306.00, 375.00),'T102': (76.37, 93.35),'T103': (500,50000000),'T104': (500.00, 50000000),'T105': (11.40,12.60),'T106': (3.14, 3.47),
# 'T107': (-12.60, -11.40), 'T108': (11.40, 12.60),'T109': (3.14, 3.47)
# }

class colors:
    RESET = '\033[0m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    BLUE = '\033[29m'

class MediaResourcesApp:
    def __init__(self, root):

        #  self.line_data = " "
        self.test_failed = False
        self.root = root
        self.root.title("SONEIL")
        self.root.geometry("800x480")
        self.root.attributes("-topmost", True)
        self.start_clicked = False
        self.offline_mode = False
        self.start_enabled = False
        self.stop_enabled = False
        self.reset_enabled = True
        self.submit_enabled = False
        self.reading = True  # Flag to control reading threads
        self.read_threads = []  # List to hold all read threads
        self.logger = None
        self.current_barcode = None

        # Header Label
        self.pass_label = tk.Label(root, text="CC - 80A , Commercial", font=("Arial", 24), width=25, height=2, bg="white")
        self.pass_label.pack(pady=5)

        # barcode Label
      
        self.barcode_label = tk.Label(text=f"S/N", font=("Arial", 14),width= 5 , bg="white", anchor="w")
        self.barcode_label.place(x=10, y=10)

        self.entry = tk.Entry(root, font=("Arial", 14), width=15)
        self.entry.place(x=10, y=30)
        self.entry.focus_set()

        self.user_label = tk.Label(text=f"User", font=("Arial", 14),width= 5 , bg="white", anchor="w")
        self.user_label.place(x=630, y=10)

        self.entry1 = tk.Entry(root, font=("Arial", 14), width=15)
        self.entry1.place(x=630, y=30)

         # Button to submit the input
        self.submit_button = tk.Button(root, text="Submit", command=self.submit_button_func)
        self.submit_button.place(x=700, y=60)

        #Clear button
        self.clear_button = tk.Button(root, text="Clear", command=self.clear_button_func)
        self.clear_button.place(x=10, y=60)

        # Create Canvas
        self.canvas = tk.Canvas(root, width=800, height=400, bg="white", highlightthickness=0)
        self.canvas.pack()
        self.status_label = tk.Label(self.root, text="", font=("Arial", 16), fg="blue")
        self.status_label.pack(pady=10)

        # READY (Reset) Button
        self.reset_button = self.canvas.create_oval(150, 30, 250, 130, fill="lightyellow", outline="gold", width=5)
        self.reset_text = self.canvas.create_text(200, 80, text="READY", font=("Arial", 16, "bold"))
        

        # START Button
        self.start_button = self.canvas.create_oval(370, 30, 470, 130, fill="lightgreen", outline="gold", width=5)
        self.start_text = self.canvas.create_text(420, 80, text="START", font=("Arial", 16, "bold"))

        # STOP Button
        self.stop_button = self.canvas.create_oval(590, 30, 690, 130, fill="tomato", outline="gold", width=5)
        self.stop_text = self.canvas.create_text(640, 80, text="RESET", font=("Arial", 16, "bold"))

     # S1 to S16 Buttons
        self.draw_s_buttons()
        self.test_results = {}
        self.test_point1 =[]
        self.test_point2 =[]
        self.test_point3 =[]
        self.test_point4 =[]
        self.test_point5 =[]
        self.test_point6 =[]
        self.test_point7 =[]
        self.test_point8 =[]
        self.test_point9 =[]
        self.test_point10 =[]
        self.test_point11 =[]
        self.test_point12 =[]
        self.test_point13 =[]
        self.test_point14 =[]
        self.test_point15 =[]
        self.test_point16 =[]

    def show_progress_messagebox(self, title="Test Progress", message="Running...", max_steps=4):
        self.progress_popup = tk.Toplevel(self.root)
        self.progress_popup.title(title)
        self.progress_popup.geometry("300x100")
        self.progress_popup.resizable(False, False)
        self.progress_popup.grab_set()  # Optional: make it modal-like
        self.progress_popup.attributes("-topmost", True)

        tk.Label(self.progress_popup, text=message, font=("Arial", 11)).pack(pady=10)

        self.popup_progress = ttk.Progressbar(self.progress_popup, orient="horizontal", length=250, mode="determinate")
        self.popup_progress.pack()
        self.popup_progress["maximum"] = max_steps
        self.popup_progress["value"] = 0

        self.progress_popup.update()

    def update_progress_messagebox(self, message=None):
        self.popup_progress["value"] += 1
        if message:
            for widget in self.progress_popup.winfo_children():
                if isinstance(widget, tk.Label):
                    widget.config(text=message)
        self.progress_popup.update()
    
    def close_progress_messagebox(self):
        if hasattr(self, 'progress_popup'):
            self.progress_popup.destroy()



        
    def clear_button_func(self):

        self.entry.delete(0, tk.END)  # Clear the entry box
        
    def submit_button_func(self):
        if self.submit_enabled or self.offline_mode :
            return
          
        # barcode = self.entry.get().strip()
        barcode = self.entry.get().strip().replace('\r', '').replace('\n', '')
        user_name = self.entry1.get().strip()
        self.reset_enabled = False
        
        global log_id
        global barcode_id
        if barcode.startswith('CC'):
            if barcode:
                log_id = barcode
                print(f"Scanned barcode: {barcode}")
                barcode_id = barcode[3:] # to split the characters of barcode starting from 1.
                self.current_barcode = log_id  # Save for access in other functions
                self.setup_logger(log_id) 
                print(f"Barcode set to: {barcode_id}")
                # Create or switch logger    

            else :
                log_id = user_name
                self.current_barcode = log_id  # Save for access in other functions
                self.setup_logger(log_id)

        else:

                messagebox.showinfo(f"WRONG PROGRAM ", f" PLEASE SELECT THE CORRECT  APPLICATION")
                root.destroy()


    
        self.logger.info(f"Scanned barcode: {barcode}")
        self.logger.info(f"User Name: {user_name}")
        self.barcode_label.config(bg="lightyellow")
        self.user_label.config(bg="lightyellow")
        self.entry.config(bg="lightyellow")
        self.entry1.config(bg="lightyellow")

    
    def setup_logger(self, log_id):
        global log_filename
        log_filename = f"{log_id}.txt"
        logger = logging.getLogger('BarcodeLogger')

        # Remove previous handlers (if switching barcode)
        if logger.hasHandlers():
            logger.handlers.clear()

        logger.setLevel(logging.DEBUG)

        file_handler = logging.FileHandler(log_filename)
        formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        self.logger = logger


    def draw_s_buttons(self):
        button_radius = 30
        spacing = 30
        start_x = 60
        row1_y = 180
        row2_y = 270
        self.s_buttons = {}  # To hold oval object IDs for S1 to S16


        # Draw S1 to S8
        for i in range(8):
            x1 = start_x + i * (button_radius * 2 + spacing)
            x2 = x1 + button_radius * 2
            y1 = row1_y
            y2 = y1 + button_radius * 2
            oval = self.canvas.create_oval(x1, y1, x2, y2, fill="lightcyan", outline="gold", width=5)
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=f"S{i+1}", font=("Arial", 16, "bold"))
            self.s_buttons[f"S{i+1}"] = (oval, (x1, y1, x2, y2))  # Save reference
            setattr(self, f"s{i+1}_oval_id", oval)  # Store as instance variable
        # Draw S9 to S16
        for i in range(8):
            x1 = start_x + i * (button_radius * 2 + spacing)
            x2 = x1 + button_radius * 2
            y1 = row2_y
            y2 = y1 + button_radius * 2
            oval = self.canvas.create_oval(x1, y1, x2, y2, fill="lightcyan", outline="gold", width=5)
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=f"S{i+9}", font=("Arial", 16, "bold"))
            self.s_buttons[f"S{i+9}"] = (oval, (x1, y1, x2, y2))  # Save reference
            setattr(self, f"s{i+9}_oval_id", oval)  # Store as instance variable
        
        ########################################################################################################
        
        # Bind button clicks
        self.canvas.tag_bind(self.reset_button, "<Button-1>", lambda event: self.reset_clicked_func())
        self.canvas.tag_bind(self.reset_text, "<Button-1>", lambda event: self.reset_clicked_func())
        self.canvas.tag_bind(self.start_button, "<Button-1>", lambda event: self.start_clicked_func())
        self.canvas.tag_bind(self.start_text, "<Button-1>", lambda event: self.start_clicked_func())
        self.canvas.tag_bind(self.stop_button, "<Button-1>", lambda event: self.stop_clicked_func())
        self.canvas.tag_bind(self.stop_text, "<Button-1>", lambda event: self.stop_clicked_func())
        self.canvas.bind( "<Button-1>", self.on_canvas_click)
        
        # Detect available serial ports
        self.serial_port = None
        available_ports = [port.device for port in serial.tools.list_ports.comports()]
        
        self.serial_port = None
        self.serial_port_name = "/dev/ttyACM0" if os.path.exists("/dev/ttyACM0") else "/dev/serial0"
       
        try:
            self.serial_port = serial.Serial(self.serial_port_name, 115200, timeout=2)
            time.sleep(1)
            threading.Thread(target=self.receive_data, daemon=True).start()  # Start continuous listening
        except serial.SerialException as e:
            # messagebox.showerror("Serial Error", f"Error opening {self.serial_port_name}: {e}")
            self.offline_mode = True
   
    def on_canvas_click(self, event):
        x, y = event.x, event.y
        for label, (oval_id, (x1, y1, x2, y2)) in self.s_buttons.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.popup_message(label)
                break

    
    def popup_message(self, label):

        status = self.test_results.get(label, "UNKNOWN")
        if status == "S1":
            fail_message1 = (self.test_point1)
            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message1}")

        elif status == "S2":
            fail_message2 = (self.test_point2)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message2}")
        elif status == "S3":
            fail_message3 = (self.test_point3)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message3}")
        elif status == "S4":
            fail_message4 = (self.test_point4)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message4}")
        elif status == "S5":
            fail_message5 = (self.test_point5)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message5}")
        elif status == "S6":
            fail_message6 = (self.test_point6)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message6}")
        elif status == "S7":
            fail_message7 = (self.test_point7)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message7}")
        elif status == "S8":
            fail_message8 = (self.test_point8)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message8}")
        
        elif status == "S9":
            fail_message9 = (self.test_point9)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message9}")
        elif status == "S10":
             fail_message10= (self.test_point10)
             messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message10}")

        elif status == "S11":
            fail_message11 = (self.test_point11)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message11}")
        
        elif status == "S12":
            fail_message12 = (self.test_point12)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message12}")
        elif status == "S13":
            fail_message13 = (self.test_point13)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message13}")
        elif status == "S14":
            fail_message14 = (self.test_point14)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message14}")
        elif status == "S15":
            fail_message15 = (self.test_point15)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message15}")
        elif status == "S16":
            fail_message16 = (self.test_point16)

            messagebox.showinfo(f"{label} FAILED Test Points", f"The {label} points failed:\n{fail_message16}")
        else :
             print(" ")

    

    def reset_clicked_func(self):
        if self.reset_enabled or self.offline_mode :
            return
        self.start_enabled = True
        self.stop_enabled = False
        self.root.after(0, self.update_label, "READY")
       


    def start_clicked_func(self):
        if not self.start_enabled or self.offline_mode:
            return
        self.send_command("START")
        # time.sleep(1.0)
        # self.send_pi1_command("START")
        # time.sleep(1.0)
        self.start_clicked = True
        self.reset_enabled = True
        self.start_enabled = False
        self.submit_enabled = True
        
        
        time.sleep(5)
        threading.Thread(target=self.main, daemon=True).start()

# ------------------------------------------Webhook Log---------------------------------------------
    def send_result_to_google_sheet(
        self,
        verdict,
        max_current="",
        backend_url="",
        board_version="",
        firmware_version="",
        avr_flash="",
        offline_dumb="",
        voltage_cal=" ",
        wifi_ssid=" ",
        details=""
    ):
        webhook_url = "https://script.google.com/macros/s/AKfycbxs0ictK_ZLxxRZzcU3ZlKCmOU239cYfdLwfgWbcSghheJpyAo4LEGQTCGNF5ds8byP/exec"

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hostname = self.entry1.get().strip()
        serial_no = str(barcode_id) if 'barcode_id' in globals() else ""

        payload = {
            "Timestamp": timestamp,
            "Hostname": hostname,
            "Serial": serial_no,
            "Max Current": str(max_current),
            "Backend URL": str(backend_url),
            "Board Version": str(board_version),
            "Firmware Version": str(firmware_version),
            "AVR Flash": str(avr_flash),
            "Offline Dumb": str(offline_dumb),
            "Voltage Cal": str(voltage_cal),
            "Wifi Test": str(wifi_ssid),
            "Verdict": str(verdict),
            "Details": str(details),
            "SheetName": "CC"
        }

        try:
            response = requests.post(webhook_url, json=payload, timeout=40)
            print("Google Sheet:", response.status_code, response.text)
            if self.logger:
                self.logger.info(f"Google Sheet upload: {response.status_code} {response.text}")
        except Exception as e:
            print("Failed to send to Google Sheet:", e)
            if self.logger:
                self.logger.error(f"Failed to send to Google Sheet: {e}")


# -----------------------------------------------------------------------------------------------------


# ------------------------------------------Details Colums---------------------------------------------

    def build_test_details(
        self,
        avr_flash="",
        board_version="",
        firmware_version=" ",
        offline_dumb="",
        offline_plug_charge="",
        serial_no="",
        max_current="",
        backend_url="",
        avr_log_max="",
        avr_log_set="",
        wifi_status="",
        post_serial="",
        post_max_current="",
        post_backend_url="",
        post_avr_log_max="",
        post_avr_log_set="",
        verdict="PASS"
    ):
        lines = []

        if avr_flash:
            lines.append(f"PASS: AVR Flash: {avr_flash}A firmware upload initiated")

        lines.append("PASS: AVR Passcode: updated successfully")

        if board_version:
            lines.append(f"PASS: Board Version (STMVersion): {board_version}")
        
        if(firmware_version):
            lines.append(f"PASS: Firmware Version : {firmware_version}")

        if offline_dumb != "" and offline_plug_charge != "":
            lines.append(
                f"PASS: Offline Dumb Charging: "
                f"OfflineDumbCharging={offline_dumb}, "
                f"OfflinePlugAndChargeToggle={offline_plug_charge}"
            )

        if serial_no:
            lines.append(f"PASS: Serial Number: {serial_no}")

        if max_current:
            lines.append(f"PASS: Max Current: {max_current}A")

        if backend_url:
            lines.append(f"PASS: Backend URL: {backend_url}")

        if avr_log_max != "" and avr_log_set != "":
            lines.append(
                f"PASS: AVR Logs: max_current={avr_log_max}, "
                f"set_current={avr_log_set} (matches {max_current}A)"
            )

        if post_serial:
            lines.append(f"PASS: Post-Reboot Serial: {post_serial}")

        if post_max_current:
            lines.append(f"PASS: Post-Reboot Max Current: {post_max_current}A")

        if post_backend_url:
            lines.append(f"PASS: Post-Reboot Backend URL: {post_backend_url}")

        if post_avr_log_max != "" and post_avr_log_set != "":
            lines.append(
                f"PASS: Post-Reboot AVR Logs: max_current={post_avr_log_max}, "
                f"set_current={post_avr_log_set} (matches {post_max_current}A)"
            )

        if wifi_status != "":
            if str(wifi_status) == "0":
                lines.append("PASS: Post-Reboot WiFi Status: not connected as expected (wifi_status=0)")
            elif str(wifi_status) == "1":
                lines.append("PASS: WiFi Status: connected (wifi_status=1)")

        if verdict == "FAIL":
            lines.insert(0, "FAIL: One or more validation checks failed")

        return "\n".join(lines)
    


# -----------------------------------------------------------------------------------------------------
   

    def upload_to_github(self, log_id, log_filename):
        GITHUB_TOKEN = " "
        REPO = "Soneil-Sparkfun/TestLog"
        GITHUB_FILE_PATH = f"SPARK_TEST_V1.2/{log_id}.txt"
        LOCAL_FILE = log_filename

        url = f"https://api.github.com/repos/{REPO}/contents/{GITHUB_FILE_PATH}"
        headers = {
            "Authorization": f"token {GITHUB_TOKEN}",
            "Accept": "application/vnd.github.v3+json"
        }

        try:
            response = requests.get(url, headers=headers)
            sha = response.json()["sha"] if response.status_code == 200 else None

            with open(LOCAL_FILE, "rb") as f:
                content = base64.b64encode(f.read()).decode()

            data = {
                "message": f"Upload log {log_id}",
                "content": content,
            }
            if sha:
                data["sha"] = sha

            response = requests.put(url, headers=headers, json=data)

            if response.status_code in [200, 201]:
                print("File uploaded to GitHub successfully.")
                self.root.after(0, lambda: messagebox.showinfo("Upload Status", "File uploaded to GitHub successfully."))
            else:
                print("Failed uploading file to GitHub.")
                self.root.after(0, lambda: messagebox.showinfo("Upload Status", f"Upload failed: {response.status_code}"))
        except requests.exceptions.HTTPError as http_err:
            self.root.after(0, lambda: messagebox.showerror("HTTP Error", f"HTTP error occurred: {http_err}"))
        except requests.exceptions.ConnectionError:
            self.root.after(0, lambda: messagebox.showerror("Connection Error", "Failed to connect to GitHub."))
        except requests.exceptions.RequestException as err:
            self.root.after(0, lambda: messagebox.showerror("Error", f"An unexpected error occurred:\n{err}"))

        finally :
            self.canvas.itemconfig(self.stop_button, fill="tomato")
            self.canvas.itemconfig(self.stop_text, text="RESET")

    def stop_clicked_func(self):
        if not self.stop_enabled or self.offline_mode:
            return
        # self.send_command("STOP")
        self.logger.info('end')
        
        self.logger.info('...............................................................................')

        self.entry.config(bg="white")
        self.entry1.config(bg="white")
        self.barcode_label.config(bg="white")
        self.user_label.config(bg="white")

        self.canvas.itemconfig(self.s1_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s2_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s3_oval_id, fill="lightcyan")       
        self.canvas.itemconfig(self.s4_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s5_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s6_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s7_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s8_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s9_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s10_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s11_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s12_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s13_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s14_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s15_oval_id, fill="lightcyan")
        self.canvas.itemconfig(self.s16_oval_id, fill="lightcyan")
        
        self.stop_enabled = False
        self.reset_enabled = True
        self.submit_enabled = False
        self.pass_label.config(bg="lightyellow")
        self.root.after(0, self.update_label, "TEST FINISHED")
        for i in range(1, 17):
         getattr(self, f"test_point{i}").clear()
        self.entry.delete(0, tk.END)  # Clear the entry box

        threading.Thread(target=self.upload_to_github, args=(log_id, log_filename), daemon=True).start()
        
            
    def send_command(self, command):
        try:
            if not self.serial_port.is_open:
                self.serial_port.open()
            self.serial_port.write((command + "\n").encode())
        except serial.SerialException as e:
            messagebox.showerror("Serial Write Error", str(e))

    def receive_data(self):
        while True:
            try:
                if self.serial_port and self.serial_port.is_open:
                    received = self.serial_port.readline().decode().strip()
                    if received:
                        print("Received:", received)
                        self.root.after(0, self.update_label, received)
            except Exception as e:
                print("Serial read error:", e)

    def update_label(self, received):
        self.pass_label.config(text=received)
        if received == "READY":
            self.pass_label.config(bg="lightyellow")
        elif received == "TEST STARTED":
            self.pass_label.config(bg="lightyellow")
        # elif received == "TEST FINISHED":
        #     self.pass_label.config(bg="lightyellow")
        elif received == "TEST PASS":
            self.pass_label.config(bg="lightgreen")
            self.canvas.itemconfig(self.stop_button, fill="lightblue")
            self.canvas.itemconfig(self.stop_text, text="DATA")
        elif received == "TEST FAIL":
            self.pass_label.config(bg="red")
            self.canvas.itemconfig(self.stop_button, fill="lightblue")
            self.canvas.itemconfig(self.stop_text, text="DATA")
        self.reset_clicked = False
        self.start_clicked = False

    def main(self):

        arduino_ports = self.find_arduino_ports(TARGET_VID, TARGET_PID, name_to_location)
        ESP_ports = self.find_ESP_ports(ESP_TARGET_VID, ESP_TARGET_PID, name_to_location)
        serial_ports = []
        esp_serial_ports = []
        voltages_reached = {port: False for port in arduino_ports}
        
        for port in arduino_ports:
            try:
                ser = serial.Serial(port, 115200)
                serial_ports.append((ser, port))
                print(f"Arduino connected at {port}")
                
            except serial.SerialException as e:
                 print(f"Error opening Arduino serial port {port}: {e}")

            # --- Open ESP ports ---
        for port in ESP_ports:
            try:
                ser = serial.Serial(port, 115200)
                esp_serial_ports.append((ser, port))
                print(f"ESP connected at {port}")
                
            except serial.SerialException as e:
                print(f"Error opening ESP serial port {port}: {e}")


       
        for ser, port in serial_ports :
            thread = threading.Thread(target=self.read_and_print_data, args=(ser, port, voltages_reached), daemon=True)
            thread.start()

        for ser, port in esp_serial_ports:
            thread = threading.Thread(target=self.read_and_print_ESP, args=(ser, port), daemon=True)
            thread.start()
        
        self.run_fullresistance_test(serial_ports, esp_serial_ports, voltages_reached)


    def find_arduino_ports(self, vid, pid, name_to_location):
        ports = serial.tools.list_ports.comports()
        matching_ports = {
            name: port.device
            for name, location in name_to_location.items()
            for port in ports
            if port.vid == vid and port.pid == pid and port.location == location
        }
        # print(len(matching_ports))
        # print(len(name_to_location))
        # if len(matching_ports) != len(name_to_location):
        #     #  messagebox.showerror("Serial Error", f"Error opening arduino Serial Port")
            
        return matching_ports

    def find_ESP_ports(self, vid, pid, name_to_location):
        ports = serial.tools.list_ports.comports()
        matching_ports = {
            name: port.device
            for name, location in name_to_location.items()
            for port in ports
            if port.vid == vid and port.pid == pid and port.location == location
        }
        # print(len(matching_ports))
        # print(len(name_to_location))
        # if len(matching_ports) != len(name_to_location):
        #      messagebox.showerror("Serial Error", f"Error opening esp  Serial Port")
            
        return matching_ports
   
   
    def read_and_print_data(self, ser, port, voltages_reached):
      
        global ac_input
        self.reading = True
        try:
            while self.reading:
                time.sleep(2)
                if ser is None or not ser.is_open:
                    ser.open()  # Port is closed, exit thread
                if ser.in_waiting > 0:
                    try:
                        line = ser.readline().decode('utf-8', 'ignore').rstrip()
                        
                        self.line_data = line
                        #print(self.line_data)

                        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                        if line.startswith('T'):
                            
                            voltage = float(line.split(':')[-1].strip().split()[0])
                            
                            voltage_id = line.split(':')[0].strip()
                            
                            lower_limit, upper_limit = voltage_limits.get(voltage_id, (0, 0))
                            
                           


                            if 'T101' == voltage_id or \
                                'T102' == voltage_id or  \
                                'T103' == voltage_id or \
                                'T104' == voltage_id or \
                                'T105' == voltage_id or \
                                'T106' == voltage_id or\
                                'T107' == voltage_id or  \
                                'T108' == voltage_id or \
                                'T109' == voltage_id or\
                                'T110' == voltage_id :

                                if lower_limit <= voltage <= upper_limit :
                                    voltages_reached[port] = True
                                    print(f"{current_time} {port}: {line} {colors.GREEN} PASS {colors.RESET}")
                                    self.logger.info(f'Received from Serial Port {port}: {line} {(lower_limit, upper_limit)}')

                                # elif voltage == float('inf') or voltage >= 500:
                                #     voltages_reached[port] = True
                                #     print(f"{current_time} {port}: {line} {colors.GREEN} PASS {colors.RESET}")
                                #     self.logger.info(f'Received from Serial Port {port}: {line} {(lower_limit, upper_limit)}')
                                   
                               
                                else :
                                    voltages_reached[port] = False
                                    # print((line))
                                    print(f"{current_time} {port}: {line} {colors.RED} FAIL {colors.RESET}")
                                    self.logger.info(f'Received from Serial Port {port}: ***{line} {(lower_limit, upper_limit)}')
                                    
                                    if 'T101' == voltage_id or 'T102' == voltage_id or 'T103' == voltage_id or 'T104' == voltage_id :
                                        self.test_point1.append(f"{line}")
                                    elif 'T105' == voltage_id or 'T106' == voltage_id or 'T107' == voltage_id or 'T108' == voltage_id or 'T109' == voltage_id or 'T110' == voltage_id :
                                        self.test_point3.append(f"{line}")
                                    
                                    else :
                                        print ("Not a test point ")


                            # elif voltage == float('inf') or voltage >= 500:
                            else:
                                voltages_reached[port] = True
                                print(f"{current_time} {port}: {line} N/A")
                                self.logger.info(f'Received from Serial Port {port}: {line}')

                            if 'T110' == voltage_id :
                                ac_input = voltage
                                # print (voltage)
                                
                            

                    except UnicodeDecodeError as e:
                        print(f"UnicodeDecodeError on port {port}: {e}")
                else:
                    time.sleep(0.05)
        except (OSError, serial.SerialException) as e:
            print(f"Port {port} closed or error: {e}")
        except Exception as e:
            print(f"Unexpected error in read thread for port {port}: {e}")
    
    def read_and_print_ESP(self, ser, port):
        global ip_address
        global read_voltage
        global read_voltage_1
        global cal_voltage
        global voltage_error
        global url_check
        global dumpcharge_check
        global offset_voltage_check
        global current_check
        global bbversion_check
        global wifi_setup
        global wifi_status1
        global wifi_status0 
        global offline_mode_check
        global info_check
        global config_data
        global avr_log
        global firmware_v

        self.reading = True
        # print("esp reading")
        try:
            while self.reading:
                if ser.in_waiting > 0:
                    try:
                        line = ser.readline().decode('utf-8', 'ignore').rstrip()
                        # print(line)

                        if 'IP address: 192.168.4.2' in line:

                            ip_address = line
                            print(f"{ip_address} [ESP ip address]")

                        elif  line.startswith('Measured Voltage :'):   

                            read_voltage = line


                        elif  line.startswith('value from the soneil board:'):

                            read_voltage_1 = line

                        elif  line.startswith('Calibrated Voltage: {"voltage":'): 

                            cal_voltage = line
                            

                        elif  line.startswith('Response: Voltage offset updated with'):

                            offset_voltage_check = line
                           

                        elif line.startswith('Response: Charger maximum current limit'):

                            current_check = line
                            

                        elif line.startswith('Response: Backend OCPP URL updated '):

                            url_check = line

                        elif line.startswith('Response: Disabling the offline Dumb charing'):

                            dumpcharge_check = line

                        elif line.startswith('Response: avr hardware version updated to value 1480'): 
                            
                            bbversion_check = line  

                        elif line.startswith('Response: WiFi credentials updated. Rebooting...'): 
                            
                            wifi_setup = line 

                        elif line.startswith('Response: {"wifi_status": 1}'): 
                            
                            wifi_status1 = line  

                        elif line.startswith('Response: {"wifi_status": 0}'): 
                            
                            wifi_status0 = line  

                        elif line.startswith('Response: Entering Offline mode. Charger will reboot'):
                            offline_mode_check = line

                        elif line.startswith('Response: {"firmware_Version":'):

                            info_check = line
                        
                        elif line.startswith('Read voltage Failed'):

                            voltage_error = line
                        
                        elif line.startswith('Response: {"AllowOfflineTxForUnknownId":'): 
                            
                            config_data = line

                        elif line.startswith('Response: {"voltage":'): 
                            
                            avr_log = line
                     


                        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        print(f"{current_time} [ESP {port}]: {line}")
                        self.logger.info(f"Received from ESP {port}: {line}")
                    except UnicodeDecodeError as e:
                        print(f"UnicodeDecodeError on ESP port {port}: {e}")
                else:
                    time.sleep(0.05)
        except (OSError, serial.SerialException) as e:
            print(f"ESP Port {port} closed or error: {e}")
        except Exception as e:
            print(f"Unexpected error in ESP read thread {port}: {e}")


    def run_fullresistance_test(self,serial_ports, esp_serial_ports, voltages_reached):
        
        global t1, t2, t3, t4, t5, t6, t7, t8, t9, t10, t11, t12, t13, t14, t15, t16
       
        
        # print(self.line_data)
        
        # for key, value in list(voltages_reached.items())[:5]:
        #     print (f"{key} : {value}")

        try:
            while True:

                time.sleep(1)
                self.send_command_to_all(serial_ports,'GOFF')
                self.send_command_to_all(serial_ports,'OFF')     
                time.sleep(0.5) 

                self.root.after(0, self.update_label, "RESISTANCE TEST")
                time.sleep(0.5)
                self.show_progress_messagebox(title="Resistance Test", message="Testing L1...", max_steps=2)

                # CP Resistance
                self.update_progress_messagebox("Testing CP...")
                
                self.send_command_to_all(serial_ports,'#10110001')
            
                self.send_command_to_all(serial_ports,'RC')
                
                time.sleep(1)

               
                if all(voltages_reached) and serial_ports:
                   
                    print(f"Resistance Test CP: PASS")
                    print("    ")
                    t4 = True
                    # self.canvas.itemconfig(self.s1_oval_id, fill="lightgreen")
                    
                    
                            
                else :
                    print(f"Resistance Test CP: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s1_oval_id, fill="red")
                    self.test_results["S1"] = "S1"
                    t4 = False
                   
                time.sleep(0.5)
                self.update_progress_messagebox("Resistance Test Complete!")

                time.sleep(1)
                self.close_progress_messagebox()

                if all([t4]):

                    self.canvas.itemconfig(self.s1_oval_id, fill="lightgreen")
                    test_failed = False

                else:

                    self.canvas.itemconfig(self.s1_oval_id, fill="red")
                    # self.test_results["S1"] = "S1"
                    test_failed = True
                    self.root.after(0, self.update_label, "TEST FAIL")
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    return

                #Turn ON the Power

                time.sleep(1)

                self.root.after(0, self.update_label, "POWER")

                self.send_command_to_all(serial_ports,'ON')
                time.sleep(0.5)

                self.send_command_to_all(serial_ports,'#01110010')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"Board Powered ON")
                    print("    ")
                    t5 = True
                    test_failed = False
                    self.canvas.itemconfig(self.s2_oval_id, fill="lightgreen")  
                            
                else :
                    print(f"No Input Power")
                    print("    ")
                    self.canvas.itemconfig(self.s2_oval_id, fill="red")
                    messagebox.showinfo("Board Status","No input Power")
                    t5 = False
                    test_failed = True
                    self.root.after(0, self.update_label, "TEST FAIL")
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    return 

                time.sleep(0.5)

                self.root.after(0, self.update_label, "VOLTAGE TEST")
                time.sleep(0.5)
                self.show_progress_messagebox(title=" Bottom Board Voltage Test", message="Testing AC VOLTAGE...", max_steps=6)

                #Bottom board input AC voltage measurement
               
                self.update_progress_messagebox("Testing AC INPUT VOLTAGE")
                self.send_command_to_all(serial_ports,'#10110100')
                self.send_command_to_all(serial_ports,'VOLTAGE')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"AC INPUT VOLTAGE: PASS")
                    print("    ")
                    t11= True
                    # self.canvas.itemconfig(self.s9_oval_id, fill="lightgreen")
                    
                    
                            
                else :
                    print(f"AC INPUT VOLTAGE: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s9_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t11 = False
                
                #Bottom Board 12V Measurement
                time.sleep(1)
                self.update_progress_messagebox("Testing 12V...")
                self.send_command_to_all(serial_ports,'#01110010')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"12V: PASS")
                    print("    ")
                    t6 = True
                    # self.canvas.itemconfig(self.s5_oval_id, fill="lightgreen")
                    
                    
                            
                else :
                    print(f"12V: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t6 = False
                

                #Bottom Board 3.3V Measurement
                time.sleep(1)
                self.update_progress_messagebox("Testing 3.3V...")
                self.send_command_to_all(serial_ports,'#10110010')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"3.3V: PASS")
                    print("    ")
                    t7 = True
                    # self.canvas.itemconfig(self.s6_oval_id, fill="lightgreen")
                    
                    
                            
                else :
                    print(f"3.3V: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s6_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t7 = False


                #Bottom Board -12V Measurement
                time.sleep(1)
                self.update_progress_messagebox("Testing -12V...")
                self.send_command_to_all(serial_ports,'#01110011')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"-12V: PASS")
                    print("    ")
                    t8 = True
                    # self.canvas.itemconfig(self.s7_oval_id, fill="lightgreen")
                          
                else :
                    print(f"-12V: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s7_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t8 = False

                #Top Board 12V Measurement
                time.sleep(1)
                self.progress_popup.title("Top Board Voltage Test")
                self.update_progress_messagebox("Testing 12V...")

                self.send_command_to_all(serial_ports,'#10110011')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"12V: PASS")
                    print("    ")
                    t9 = True
                    # self.canvas.itemconfig(self.s8_oval_id, fill="lightgreen")
                                      
                else :
                    print(f"12V: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s8_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t9 = False
                

                #Top Board 3.3V Measurement
                time.sleep(1)
                self.update_progress_messagebox("Testing 3.3V...")
                self.send_command_to_all(serial_ports,'#01110100')
                self.send_command_to_all(serial_ports,'V')
                time.sleep(1)

                if all (voltages_reached.values()) and serial_ports:
                   
                    print(f"3.3V: PASS")
                    print("    ")
                    t10= True
                    # self.canvas.itemconfig(self.s9_oval_id, fill="lightgreen")
                            
                else :
                    print(f"3.3V: FAIL")
                    print("    ")
                    # self.canvas.itemconfig(self.s9_oval_id, fill="red")
                    self.test_results["S3"] = "S3"
                    t10 = False

                time.sleep(1)
                self.update_progress_messagebox("Voltage Test Complete!")
                time.sleep(1)
                self.close_progress_messagebox()

                if all([t6, t7, t8, t9, t10, t11]):
                    
                    self.send_command_to_all(serial_ports,'GON')
                    time.sleep(1)

                    self.canvas.itemconfig(self.s3_oval_id, fill="lightgreen")
                    test_failed = False

                else:
                    self.send_command_to_all(serial_ports,'GON')
                    time.sleep(1)

                    self.canvas.itemconfig(self.s3_oval_id, fill="red")
                    test_failed = True
                    self.root.after(0, self.update_label, "TEST FAIL")
                    time.sleep(0.5)
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1)  
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    return

                time.sleep(0.5)
                self.root.after(0, self.update_label, "LED TEST")
                result = messagebox.askyesno("LED TEST", "Are all the LEDs on the Top Board ON?")

                if result:  # User clicked Yes
                    self.canvas.itemconfig(self.s4_oval_id, fill="lightgreen")
                    test_failed = False
                    
                else:       # User clicked No
                    self.canvas.itemconfig(self.s4_oval_id, fill="red")
                    test_failed = True
                    self.root.after(0, self.update_label, "TEST FAIL")
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    return

                time.sleep(0.5)
                # self.send_command_to_all(serial_ports,'OFF')     
                # time.sleep(0.5)
                self.root.after(0, self.update_label, "COMMUNIATION TEST")
                time.sleep(0.5)
                self.show_progress_messagebox(title=" COMMUNIATION TEST ", message="Sending Barcode...", max_steps=19)
                time.sleep(0.5)
                
                self.send_command_to_all(serial_ports, f"barcode_{barcode_id}")
                time.sleep(5)#5
                self.update_progress_messagebox("AVR Update and Setup Serial # ...")
                self.send_command_to_all(serial_ports,'COM80')
                time.sleep(25) #50

                self.update_progress_messagebox("Power Cycle...")
                self.send_command_to_all(serial_ports,'OFF')
                time.sleep(2)
                self.send_command_to_all(serial_ports,'ON')
                time.sleep(20)
                self.send_command_to_all(serial_ports,'GON')
                time.sleep(1)

              
# ------------------------------------------------------------------------------------------------------------------

                # ESP COMMUNICATION
                self.update_progress_messagebox(" Start API Communication ...")
                self.send_command_to_ESP(esp_serial_ports, f"barcode_{log_id}")
                time.sleep(10)
                # print(f"log id:{log_id}")
                # print(f"IP address: {ip_address}")
                

                if ip_address == 'IP address: 192.168.4.2':

                    print (ip_address)
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("WiFi Status"," Not Connected")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return



# ---------------------------Current Limit------------------------------

                self.update_progress_messagebox("Current Limt --80A-- ")
                self.send_command_to_ESP(esp_serial_ports, 'currentlimit80')
                time.sleep(5)

                if current_check.startswith('Response: Charger maximum current limit'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  CURRENT LIMIT  ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")

# ----------------------------------------------------------------------

# ------------------------Setting the URL-------------------------------
                self.update_progress_messagebox("Commercial URL ...")
                self.send_command_to_ESP(esp_serial_ports, 'Commercial')
                time.sleep(5)

                if url_check.startswith ('Response: Backend OCPP URL updated to:'):

                    # print (ip_address)
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," error on url communiction")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return

# ----------------------------------------------------------------------

# ------------------------Enable/Disable Dump Charge-------------------------------

                self.update_progress_messagebox("Enabling Offline Dump Charging ...")
                self.send_command_to_ESP(esp_serial_ports, 'disabledumpcharge') #For residential Board
                time.sleep(5)

                if dumpcharge_check.startswith ('Response: Disabling the offline Dumb charing'):

                    # print (ip_address)
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," error on enabling dump charging communication")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
# --------------------------------------------------------------------------

                self.update_progress_messagebox("Actual Voltage...")

                self.send_command_to_ESP(esp_serial_ports, f"acInput_{ac_input}")
                time.sleep(2)


               
                self.update_progress_messagebox("Measured Voltage ...")
                self.send_command_to_ESP(esp_serial_ports, "readvoltage")
                time.sleep(15)

                if read_voltage_1.startswith('value from the soneil board:'):

                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," offset voltge stetup by 1 faild")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return


                
# 2026-03-11 15:18:05 [ESP /dev/ttyICT_2]: Measured Voltage : {"voltage": 241.55}


                if read_voltage.startswith('Measured Voltage :'):

                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                
                elif voltage_error.startswith("Read voltage Failed"):
                    messagebox.showinfo("API COMMUNICATION"," READ VOLTAGE ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
            
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return

                
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," READ VOLTAGE ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                
                
                
                self.update_progress_messagebox("Voltage Offset ...")
                self.send_command_to_ESP(esp_serial_ports, 'voltageoffset')
                time.sleep(5)

                if offset_voltage_check.startswith('Response: Voltage offset updated'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")

                elif voltage_error.startswith("offset voltage Failed"):
                    messagebox.showinfo("API COMMUNICATION"," READ VOLTAGE ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
            
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," OFFSET VOLTAGE ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return

# ----------------------------Calibrated Read Voltage-----------------------------------------

                self.update_progress_messagebox("Calibrated Read Voltage ...")
                self.send_command_to_ESP(esp_serial_ports, 'calVoltage')
                time.sleep(20)

                if cal_voltage.startswith('Calibrated Voltage: {"voltage":'):
                    t12 = True
                    test_failed = False
                    
                   
                else :
                    
                    messagebox.showinfo("API COMMUNICATION"," CALIBRATED READ VOLTAGE ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------


                

# ----------------------------Bottom Board Hardware Version Setting-----------------------------------------

                self.update_progress_messagebox("Board Version 1480 ...")
                self.send_command_to_ESP(esp_serial_ports, 'BBV1480')
                time.sleep(5)

                if bbversion_check.startswith('Response: avr hardware version updated to value 1480'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  CURRENT LIMIT  ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------
# ----------------------------Local WiFi Setting-----------------------------------------

                self.update_progress_messagebox("Local WiFi Setting ...")
                self.send_command_to_ESP(esp_serial_ports, 'WiFi')
                time.sleep(20)

                if wifi_setup.startswith('Response: WiFi credentials updated. Rebooting...'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  WiFi Connection  ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------

# ---------------------------- WiFi Connection Status Checking----------------------------------------------------------

                self.update_progress_messagebox("Checking WiFi Connection Status ...")
                self.send_command_to_ESP(esp_serial_ports, 'WiFistatus1')
                time.sleep(5)

                if wifi_status1.startswith('Response: {"wifi_status": 1}'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  WiFi Connection Status ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------------------

# ---------------------------- OfflineMode Setup----------------------------------------------------------

                self.update_progress_messagebox("OfflineMode Setup ...")
                self.send_command_to_ESP(esp_serial_ports, 'offline')
                time.sleep(20)

                if offline_mode_check.startswith('Response: Entering Offline mode. Charger will reboot'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  OfflineMode Setup ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------



# ---------------------------- WiFi Connection Status Checking-----------------------------------------------

                self.update_progress_messagebox("Checking WiFi Connection Status ...")
                self.send_command_to_ESP(esp_serial_ports, 'WiFistatus1')
                time.sleep(5)

                if wifi_status0.startswith('Response: {"wifi_status": 0}'):
                    t12 = True
                    test_failed = False
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  WiFi Disconnected Status ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ------------------------------------------------------------------------------------------------------------

                # -------------------- CHARGER INFO CHECK --------------------

                self.update_progress_messagebox("Charger INFO ...")

                max_retries = 3
                retry_count = 0
                valid_response = False

                while retry_count < max_retries and not valid_response:
                    self.send_command_to_ESP(esp_serial_ports, 'info')
                    time.sleep(10)

                    if info_check.startswith('Response: {"firmware_Version":'):
                        try:
                            json_str = info_check.replace("Response: ", "").strip()
                            data = json.loads(json_str)

                            voltage = data.get("live_Voltage")
                            # read_voltage = str(voltage)
                            max_current = data.get("max_Current")
                            ocpp_url = data.get("ocpp_Url")
                            serial_number = data.get("serial_Number")
                            firmware_v = data.get("firmware_Version")

                            print(f"The firmware version is: {firmware_v}")
                            # print(f"Voltage is: {read_voltage}")


                            print(f"[Attempt {retry_count + 1}] Received Charger Info:")
                            print(f"  Voltage: {voltage} V - Pass")
                            print(f"  Max Current: {max_current} A - Pass")
                            # print(f"  Log ID: {barcode_id}")


                            self.logger.info(f"[Attempt {retry_count + 1}] live_Voltage={voltage} V, max_Current={max_current} A")
                            # --- Range checks ---
                            lower_voltage_limit = ac_input - 5
                            max_voltage_limit  = ac_input + 5

                            if voltage is None or not (lower_voltage_limit <= voltage <= max_voltage_limit):
                                print(f"Voltage out of range ({voltage} V) — retrying...")
                                retry_count += 1
                                time.sleep(3)
                                continue

                            if max_current != 80:
                                print(f"Incorrect current limit ({max_current} A) — retrying...")
                                retry_count += 1
                                time.sleep(3)
                                continue

                            if ocpp_url == "wss://ocpp.io":
                                print(f"OCPP URL: {ocpp_url} - PASS")
                                self.logger.info(f"OCPP URL: {ocpp_url} - PASS")
                            else:
                                print(f"OCPP URL: {ocpp_url} - FAIL")
                                messagebox.showinfo("API COMMUNICATION","OCPP URL Mismatch")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                t12 = False
                                self.logger.info(f"OCPP URL: {ocpp_url} - FAIL")
                                test_failed = True
                                self.root.after(0, self.update_label, "TEST FAIL")
                                

                             # Stop and clean up
                                time.sleep(0.5)
                                self.send_command_to_all(serial_ports, 'OFF')
                                time.sleep(1)
                                self.send_command("STOP")
                                self.stop_enabled = True
                                self.close_progress_messagebox()
                                time.sleep(0.5)
                                return

                            if serial_number == barcode_id:
                                print(f"Serial Number: {serial_number} - PASS")
                                self.logger.info(f"Serial Number: {serial_number} - PASS")
                            else:
                                print(f"Serial Number: {serial_number} - FAIL")
                                messagebox.showinfo("API COMMUNICATION","Serial Number Mismatch")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                t12 = False
                                self.logger.info(f"Serial Number: {serial_number} - FAIL")
                                time.sleep(1)
                                test_failed = True
                                self.root.after(0, self.update_label, "TEST FAIL")
                                

                             # Stop and clean up
                                time.sleep(0.5)
                                self.send_command_to_all(serial_ports, 'OFF')
                                time.sleep(1)
                                self.send_command("STOP")
                                self.stop_enabled = True
                                self.close_progress_messagebox()
                                time.sleep(0.5)
                                return
                
                            self.canvas.itemconfig(self.s5_oval_id, fill="lightgreen")
                            valid_response = True
                            t12 = True
                            test_failed = False

                        except json.JSONDecodeError:
                            print("Invalid JSON from ESP32 — retrying...")
                            retry_count += 1
                            time.sleep(3)
                            continue
                    else:
                        print("No valid response from ESP32 — retrying...")
                        retry_count += 1
                        time.sleep(3)

                if not valid_response:
                    messagebox.showinfo("CHARGER INFO", f"Failed after {max_retries} attempts.\nVoltage or current invalid.")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
                    self.root.after(0, self.update_label, "TEST FAIL")
                    self.logger.info("RESULT = TEST FAIL: Charger info invalid after retries")

                    # Stop and clean up
                    time.sleep(0.5)
                    self.send_command_to_all(serial_ports, 'OFF')
                    time.sleep(1)
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.close_progress_messagebox()
                    time.sleep(0.5)
                    return

# ---------------------------------------- END CHARGER INFO CHECK ------------------------------------------------------
# ------------------------------------- Fetch Config File Data ----------------------------------------------------------

                self.update_progress_messagebox("Fetch Config File Data ...")
                self.send_command_to_ESP(esp_serial_ports, 'configData')
                time.sleep(5)

                if config_data.startswith('Response: {"AllowOfflineTxForUnknownId":'):
                    # t12 = True
                    test_failed = False

                    try:
                            json_str = config_data.replace("Response: ", "").strip()
                            data = json.loads(json_str)

                            stm_version = data.get("STMVersion")
                            offline_dump = data.get("OfflineDumbCharging")
                            offline_plug_and_charge = data.get("OfflinePlugAndChargeToggle")

                            # OfflineDumbCharging
                            # OfflinePlugAndChargeToggle

                            if stm_version == "1480":
                                print(f"STM Version: {stm_version} - PASS")
                                self.logger.info(f"STM Version: {stm_version} - PASS")
                                
                            else:
                                print(f"STM Version: {stm_version} - FAIL")
                                messagebox.showinfo("API COMMUNICATION","STM Version Mismatch")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                t12 = False
                                self.logger.info(f"STM Version: {stm_version} - FAIL")
                                time.sleep(1)
                                
                            if offline_dump == "false":
                                print(f"Offline Dump Charging: {offline_dump} - PASS")
                                self.logger.info(f"Offline Dump Charging: {offline_dump} - PASS")
                                
                            else:
                                print(f"Offline Dump Charging: {offline_dump} - FAIL")
                                messagebox.showinfo("API COMMUNICATION","Offline Dump Charging Failed")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                t12 = False
                                self.logger.info(f"Offline Dump Charging: {offline_dump} - FAIL")
                                time.sleep(1)
                            
                            if offline_plug_and_charge == "false":
                                print(f"Offline Plug and Charge: {offline_plug_and_charge} - PASS")
                                self.logger.info(f"Offline Plug and Charge: {offline_plug_and_charge} - PASS")

                            else:
                                print(f"Offline Plug and Charge: {offline_plug_and_charge} - FAIL")
                                messagebox.showinfo("API COMMUNICATION","Offline Plug and Charge Failed")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                t12 = False
                                self.logger.info(f"Offline Plug and Charge: {offline_plug_and_charge} - FAIL")
                                time.sleep(1)


                    except json.JSONDecodeError:
                            print("Invalid JSON from ESP32 while fetching config data")
                            

                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  Fetch Config File Data ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------------------

# -------------------------------------------Fetch AVR Logs ------------------------------------------------------------

                self.update_progress_messagebox("Fetch AVR Logs ...")
                self.send_command_to_ESP(esp_serial_ports, 'avrLog')
                time.sleep(5)

                if avr_log.startswith('Response: {"voltage":'):
                    # t12 = True
                    test_failed = False

                    try:
                            json_str = avr_log.replace("Response: ", "").strip()
                            data = json.loads(json_str)

                            post_set_current = data.get("set_current")
                            post_max_current = data.get("max_current")
                            
                            if post_set_current == post_max_current == 80:
                                print("Set Current and Max Current are same- PASS")
                                self.logger.info("Set Current and Max Current are same- PASS")
                                
                            else:
                                print("Set Current and Max Current are different- FAIL")
                                messagebox.showinfo("API COMMUNICATION","Different Set Current and Max Current")
                                self.canvas.itemconfig(self.s5_oval_id, fill="red")
                                self.logger.info("Set Current and Max Current are different- FAIL")
                                t12 = False
                                time.sleep(1) 
                                # self.root.after(0, self.update_label,"TEST FAIL")
                                
                                
                    except json.JSONDecodeError:
                            print("Invalid JSON from ESP32 while fetching AVR logs")
                                
                    
                    # messagebox.showinfo("WiFi Status","Connected")
                else :
                    
                    messagebox.showinfo("API COMMUNICATION","  Fetch AVR Logs ERROR")
                    self.canvas.itemconfig(self.s5_oval_id, fill="red")
                    t12 = False
                    test_failed = True
             
                    time.sleep(0.5) 
                    self.send_command_to_all(serial_ports,'OFF')     
                    time.sleep(1) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    self.close_progress_messagebox()
                    time.sleep(0.5) 
                    self.root.after(0, self.update_label,"TEST FAIL")
                    return
                    # t12 = True
                    # test_failed = False


# ----------------------------------------------------------------------------------------------------------------------
                # self.update_progress_messagebox("Reset...")
                # self.send_command_to_all(serial_ports,'reset')
                # time.sleep(5) #50

                self.update_progress_messagebox("Communication Complete!")
                time.sleep(0.5)
                self.close_progress_messagebox()
                self.send_command_to_all(serial_ports,'OFF')

                break   

        finally:

            if not test_failed:

            # STOP reading thread before closing ports
            # Stop all threads safely

                time.sleep(0.5) 
                self.reading = False

                if all([t4, t5, t6, t7, t8, t9, t10, t12]):

                    print("t12 :",t12)

                    self.root.after(0, self.update_label, "TEST PASS")
                    time.sleep(0.5) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST PASS")

                    details_text = self.build_test_details(
                    avr_flash="80",
                    board_version=stm_version,
                    firmware_version=firmware_v,
                    offline_dumb=offline_dump,
                    offline_plug_charge=offline_plug_and_charge,
                    serial_no=barcode_id,
                    max_current=max_current,
                    backend_url=ocpp_url,
                    avr_log_max=post_max_current,
                    avr_log_set=post_set_current,
                    wifi_status=wifi_status0,
                    post_serial=barcode_id,
                    post_max_current=post_max_current,
                    post_backend_url=ocpp_url,
                    post_avr_log_max=post_max_current,
                    post_avr_log_set=post_set_current,
                    verdict="PASS"
                    )

                    self.send_result_to_google_sheet(
                        verdict="PASS",
                        max_current=max_current,
                        backend_url=ocpp_url,
                        board_version=stm_version,
                        firmware_version=firmware_v,
                        avr_flash="80",
                        offline_dumb="Disabled",
                        voltage_cal= f"{cal_voltage} ({offset_voltage_check})",
                        wifi_ssid=wifi_status1,
                        details=details_text
                    )

                    

                    
                    
                else :

                    self.root.after(0, self.update_label, "TEST FAIL")
                    time.sleep(2) 
                    self.send_command("STOP")
                    self.stop_enabled = True
                    self.logger.info("RESULT = TEST FAIL")
                    time.sleep(2)

                    

                    
                
                time.sleep(3)
                
                for thread in self.read_threads:
                    thread.join()

                # Now close ports
                for ser, port in serial_ports:
                    if ser and ser.is_open:
                        ser.close()

                time.sleep(3)  # Ensure all threads are stopped before closing ports

            else:

                print("Entered the fail condition")

                # details_text = self.build_test_details(
                # avr_flash="40",
                # board_version="NA",
                # offline_dumb="NA",
                # offline_plug_charge="NA",
                # serial_no="NA",
                # max_current="NA",
                # backend_url="NA",
                # avr_log_max="NA",
                # avr_log_set="NA",
                # wifi_status="NA",
                # post_serial="NA",
                # post_max_current="NA",
                # post_backend_url="NA",
                # post_avr_log_max="NA",
                # post_avr_log_set="NA",
                # verdict="FAIL"
                # )

                self.send_result_to_google_sheet(
                    verdict="FAIL",
                    max_current=" ",
                    backend_url=" ",
                    board_version=" ",
                    firmware_version=" ",
                    avr_flash=" ",
                    offline_dumb=" ",
                    voltage_cal=" ",
                    wifi_ssid=" ",
                    details=" TEST FAIL"
                )

                time.sleep(3)
                    
                for thread in self.read_threads:
                    thread.join()

                # Now close ports
                for ser, port in serial_ports:
                    if ser and ser.is_open:
                        ser.close()

                time.sleep(3)  # Ensure all threads are stopped before clos

    def send_command_to_all(self, serial_ports, command):
        print(f"Sending to Arduino: {command}")
        for arduino_port, _ in serial_ports:
            try:
                # Check if the port is closed and attempt to reopen it
                if not arduino_port.is_open:
                    try:
                        arduino_port.open()
                        print(f"Port {arduino_port.port} re-opened successfully.")
                    except Exception as e:
                        print(f"Failed to re-open port {arduino_port.port}: {e}")
                        continue  # skip this port

                # Send the command
                arduino_port.write((command + "\n").encode())
                time.sleep(0.5)  # short pause to avoid overwhelming the port

            except Exception as e:
                print(f"Error sending command to port {getattr(arduino_port, 'port', 'Unknown')}: {e}")

    def send_command_to_ESP(self, esp_serial_ports, command):
        print(f"Sending to ESP: {command}")
        for ser, port in esp_serial_ports:   # <-- corrected unpack
            try:
                if not ser.is_open:
                    try:
                        ser.open()
                        print(f"Port {port} re-opened successfully.")
                    except Exception as e:
                        print(f"Failed to re-open port {port}: {e}")
                        continue

                ser.write((command + "\n").encode())
                time.sleep(0.5)

            except Exception as e:
                print(f"Error sending command to port {port}: {e}")

# --- Run the App ---
if __name__ == "__main__":
   
    root = tk.Tk()
    app = MediaResourcesApp(root)
    root.mainloop()
