#!/usr/bin/env python3
import re
import sys
import os
import shutil
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton, QLabel, QVBoxLayout, QGroupBox, QScrollArea, QLineEdit,
    QFileDialog, QTextEdit, QListWidget, QStackedWidget, QMessageBox, QListWidgetItem, QHBoxLayout, QCheckBox,
    QComboBox
)
from PyQt5.QtCore import Qt
import json

class CheckDependenciesPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget

        self.required_packages = {
            "cubic": "cubic",
            "mkusb": "mkusb",
        }

        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(20, 20, 20, 20)
        outer_layout.addStretch()

        center_widget = QWidget()
        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignCenter)
        center_widget.setLayout(center_layout)

        title = QLabel("<b>Checking Required Packages...</b>")
        title.setAlignment(Qt.AlignCenter)
        center_layout.addWidget(title)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        self.result_label.setAlignment(Qt.AlignCenter)
        center_layout.addWidget(self.result_label)

        self.install_label = QLabel("Install missing packages with the following command:")
        self.install_label.setVisible(False)
        self.install_label.setAlignment(Qt.AlignCenter)
        center_layout.addWidget(self.install_label)

        self.install_cmd_field = QTextEdit()
        self.install_cmd_field.setReadOnly(True)
        self.install_cmd_field.setVisible(False)
        self.install_cmd_field.setFixedWidth(800)
        self.install_cmd_field.setFixedHeight(300)
        self.install_cmd_field.setStyleSheet("""
            QTextEdit {
                background-color: #f0f0f0;
                padding: 10px;
                border: 1px solid #ccc;
                border-radius: 6px;
            }
        """)
        center_layout.addWidget(self.install_cmd_field)

        self.continue_button = QPushButton("Continue to Menu")
        self.continue_button.setEnabled(False)
        center_layout.addWidget(self.continue_button)

        self.continue_button.clicked.connect(lambda: stacked_widget.setCurrentIndex(1))

        self.reload_button = QPushButton("🔄 Reload Check")
        self.reload_button.clicked.connect(self.check_packages)
        center_layout.addWidget(self.reload_button)

        outer_layout.addWidget(center_widget)
        outer_layout.addStretch()

        self.setLayout(outer_layout)

        self.check_packages()

    def check_packages(self):
        self.result_label.clear()
        self.install_label.setVisible(False)
        self.install_cmd_field.setVisible(False)
        self.install_cmd_field.clear()
        self.continue_button.setEnabled(False)

        missing = []
        output_lines = []

        for name, executable in self.required_packages.items():
            if shutil.which(executable):
                output_lines.append(f"✅ <code>{name}</code> is installed.")
            else:
                output_lines.append(f"❌ <code>{name}</code> is <b>not</b> installed.")
                missing.append(name)

        self.result_label.setText("<br>".join(output_lines))

        if not missing:
            self.continue_button.setEnabled(True)
        else:
            self.install_label.setVisible(True)

            install_cmds = []

            if "cubic" in missing:
                install_cmds.append(
                    "sudo apt-add-repository ppa:cubic-wizard/release\n"
                    "sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-keys 6494C6D6997C215E\n"
                    "sudo apt update && sudo apt install cubic"
                )

            if "mkusb" in missing:
                install_cmds.append(
                    "sudo add-apt-repository universe\n"
                    "sudo add-apt-repository ppa:mkusb/ppa\n"
                    "sudo apt update\n"
                    "sudo apt install --install-recommends mkusb mkusb-nox usb-pack-efi"
                )

            self.install_cmd_field.setText("\n\n".join(install_cmds))
            self.install_cmd_field.setVisible(True)


class HomePage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget

        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(20, 20, 20, 20)
        outer_layout.setSpacing(0)

        center_layout = QVBoxLayout()
        center_layout.setAlignment(Qt.AlignCenter)
        center_layout.setSpacing(20)

        self.create_exam_btn = QPushButton("Create Exam")
        self.read_exam_btn = QPushButton("Read in Exam")

        self.create_exam_btn.setFixedSize(300, 100)
        self.read_exam_btn.setFixedSize(300, 100)

        font = self.create_exam_btn.font()
        font.setPointSize(14)
        self.create_exam_btn.setFont(font)
        self.read_exam_btn.setFont(font)

        self.create_exam_btn.clicked.connect(lambda: stacked_widget.setCurrentIndex(2))
        self.read_exam_btn.clicked.connect(lambda: stacked_widget.setCurrentIndex(6))

        center_layout.addWidget(self.create_exam_btn)
        center_layout.addWidget(self.read_exam_btn)

        outer_layout.addStretch()
        outer_layout.addLayout(center_layout)
        outer_layout.addStretch()

        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        jump_btn = QPushButton("Jump directly to USB Flashing (after MKUsb)")
        jump_font = jump_btn.font()
        jump_font.setPointSize(11)
        jump_btn.setFont(jump_font)
        jump_btn.setStyleSheet("padding: 4px 8px;")
        jump_btn.clicked.connect(lambda: stacked_widget.setCurrentIndex(7))

        bottom_layout.addWidget(jump_btn)
        outer_layout.addLayout(bottom_layout)

        self.setLayout(outer_layout)

class CreateExamPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()

        self.stacked_widget = stacked_widget
        with open(os.path.join(os.path.dirname(__file__), "config.json")) as f:
            config = json.load(f)
            self.software_map = config["software_options"]
            self.student_config = config["studentConfig"]
        self.software_checkboxes = []

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(QLabel("Username:"))
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        layout.addWidget(QLabel("Password:"))
        layout.addWidget(self.password_input)
        self.warning_label = QLabel("")
        self.warning_label.setStyleSheet("color: red")
        self.warning_label.setVisible(False)
        layout.addWidget(self.warning_label)

        layout.addWidget(QLabel("Select Software:"))
        for software in self.software_map:
            checkbox = QCheckBox(software)
            layout.addWidget(checkbox)
            self.software_checkboxes.append(checkbox)

        self.upload_btn = QPushButton("Upload File")
        self.upload_btn.clicked.connect(self.upload_file)

        self.file_list = QListWidget()

        self.generate_script_btn = QPushButton("Generate Script")
        self.generate_script_btn.clicked.connect(self.generate_script)

        layout.addWidget(self.upload_btn)
        layout.addWidget(QLabel("Uploaded Files:"))
        layout.addWidget(self.file_list)
        layout.addWidget(self.generate_script_btn)
        self.setLayout(layout)

        self.files_dir = os.path.join(os.path.dirname(__file__), "CustomFiles")
        os.makedirs(self.files_dir, exist_ok=True)
        self.refresh_file_list()

    def upload_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open File")
        if file_name:
            base_name = os.path.basename(file_name)
            dest_path = os.path.join(self.files_dir, base_name)
            shutil.copy(file_name, dest_path)
            QMessageBox.information(self, "File Uploaded", f"File copied to: {dest_path}")
            self.refresh_file_list()

    def refresh_file_list(self):
        self.file_list.clear()
        for file in os.listdir(self.files_dir):
            file_path = os.path.join(self.files_dir, file)
            item_widget = QWidget()
            layout = QHBoxLayout()
            layout.setContentsMargins(0, 0, 0, 0)

            file_label = QLabel(file)
            remove_button = QPushButton("Remove")
            remove_button.clicked.connect(lambda _, f=file_path: self.remove_file(f))

            layout.addWidget(file_label)
            layout.addWidget(remove_button)
            item_widget.setLayout(layout)

            item = QListWidgetItem()
            item.setSizeHint(item_widget.sizeHint())
            self.file_list.addItem(item)
            self.file_list.setItemWidget(item, item_widget)

    def remove_file(self, file_path):
        try:
            os.remove(file_path)
            self.refresh_file_list()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to remove file: {str(e)}")

    def generate_script(self):
        base_dir = os.path.dirname(__file__)
        template_path = os.path.join(base_dir, "templateScript.sh")
        output_path = os.path.join(base_dir, "custom-script.sh")

        try:
            custom_files_dir = os.path.join(base_dir, "CustomFiles")
            os.makedirs(custom_files_dir, exist_ok=True)
            with open(template_path, 'r') as f:
                script = f.read()

            self.warning_label.setVisible(False)

            username = self.username_input.text().strip() or "student"
            password = self.password_input.text() or "secure1234"

            if len(password) < 8:
                self.warning_label.setText("❌ Passwort muss mindestens 8 Zeichen lang sein.")
                self.warning_label.setVisible(True)
                return

            if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
                self.warning_label.setText("❌ Passwort muss mindestens einen Buchstaben und eine Zahl enthalten.")
                self.warning_label.setVisible(True)
                return

            if " " in password:
                self.warning_label.setText("❌ Passwort darf keine Leerzeichen enthalten.")
                self.warning_label.setVisible(True)
                return

            self.student_config["username"] = username
            self.student_config["password"] = password
            config_path = os.path.join(base_dir, "config.json")
            with open(config_path, "w") as f:
                json.dump({
                    "software_options": self.software_map,
                    "studentConfig": self.student_config
                }, f, indent=4)

            script = script.replace("{{USERNAME}}", username)
            script = script.replace("{{PASSWORD}}", password)

            selected_software = [cb.text() for cb in self.software_checkboxes if cb.isChecked()]
            install_lines = []
            for name in selected_software:
                cmd = self.software_map.get(name)
                if cmd:
                    install_lines.extend(cmd.strip().splitlines())
                else:
                    install_lines.append(f"# Unknown: {name}")
            install_command = "\n".join(install_lines)

            script = self._replace_custom_commands(script, install_command)

            with open(output_path, 'w') as f:
                f.write(script)
            os.chmod(output_path, 0o755)

            student_info_path = os.path.join(custom_files_dir, "student_info.txt")
            with open(student_info_path, "w") as f:
                f.write("Name: \n")
                f.write("Matrikelnummer: \n")
                f.write("Studiengang: \n")
                f.write("Platznummer: \n")

            script_page = self.stacked_widget.widget(3)
            script_page.set_script_text(script)
            self.stacked_widget.setCurrentIndex(3)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate script: {e}")

    def _replace_custom_commands(self, script, new_line):
        lines = script.splitlines()
        start = end = None
        for i, line in enumerate(lines):
            if "# == CUSTOM COMMANDS ==" in line:
                if start is None:
                    start = i
                else:
                    end = i

        if start is not None and end is not None and start != end:
            return "\n".join(lines[:start+1] + [new_line] + lines[end:])
        else:
            raise ValueError("CUSTOM COMMANDS markers not found properly.")


class ScriptPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()

        self.script_text = QTextEdit()

        self.continue_btn = QPushButton("Continue with Cubic")
        self.continue_btn.clicked.connect(lambda: stacked_widget.setCurrentIndex(4))

        layout.addWidget(self.script_text)
        layout.addWidget(self.continue_btn)
        self.setLayout(layout)

    def set_script_text(self, text):
        self.script_text.setText(text)
        
class CubicPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.project_dir = os.path.dirname(__file__)
        outer_layout = QVBoxLayout()
        self.setLayout(outer_layout)
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        instruction = (
            "1. Open Cubic and choose a directory, where your final ISO Image will be created in\n\n"
            "2. Choose a original Ubuntu ISO\n\n"
            "3. Wait for the Chroot Terminal to open up. This might take a while.\n\n"
            "4. Click on the Files button on the top left. Select the Folder 'CustomFiles' from your project folder and click 'Copy'. "
            "Do the same with the 'custom-script.sh'\n"
        )
        explanation = QLabel(instruction)
        explanation.setWordWrap(True)
        scroll_layout.addWidget(explanation)
        go_to_dir_btn = QPushButton("Go to directory (4.)")
        go_to_dir_btn.clicked.connect(self.open_project_directory)
        scroll_layout.addWidget(go_to_dir_btn)
        scroll_layout.addWidget(QLabel("5. In the Chroot Terminal, run the following command:"))
        script_command = QLineEdit("./custom-script.sh")
        script_command.setReadOnly(True)
        scroll_layout.addWidget(script_command)
        explanation2 = QLabel(
            "\n6. Wait for the script to finish.\n"
            "   Then type the command below, replacing <adminPassword> with your actual password.\n"
            "   The password must be at least 8 characters, include one letter and one number, and contain no whitespace:"
        )
        explanation2.setWordWrap(True)
        scroll_layout.addWidget(explanation2)
        password_command = QLineEdit('echo "admin:<adminPassword>" | chpasswd')
        password_command.setReadOnly(True)
        scroll_layout.addWidget(password_command)

        instruction3 = QLabel(
            "\nClick 'Next' and wait for the next step. This might also take a while.\n\n"
            "7. In the next step, click 'Boot' in the menu (far right option) and click on the grub.cfg file.\n"
            "   Here you type 'persistent' after 'casper/vmlinuz':\n"
            "   → '... casper/vmlinuz persistent ...'\n"
            "   Then click 'Next' and finally 'Generate'.\n\n"
            "8. When the image is created: Select the 'delete all Project files' checkbox and close Cubic."
        )
        instruction3.setWordWrap(True)
        scroll_layout.addWidget(instruction3)

        self.open_cubic_btn = QPushButton("Open Cubic")
        self.open_cubic_btn.clicked.connect(self.open_cubic)
        scroll_layout.addWidget(self.open_cubic_btn)

        self.done_btn = QPushButton("Done in Cubic")
        self.done_btn.clicked.connect(lambda: stacked_widget.setCurrentIndex(5))
        scroll_layout.addWidget(self.done_btn)

        scroll_area.setWidget(scroll_content)
        outer_layout.addWidget(scroll_area)

    def open_cubic(self):
        try:
            subprocess.Popen(["cubic"])
        except FileNotFoundError:
            QMessageBox.warning(self, "Error", "Cubic not found")

    def open_project_directory(self):
        path = self.project_dir
        if not os.path.isdir(path):
            QMessageBox.warning(self, "Error", f"Directory does not exist:\n{path}")
            return

        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not open directory:\n{str(e)}")

class MkusbInstructionPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()
        self.stacked_widget = stacked_widget

        instructions = (
            "Make persistent USB with Mkusb:\n\n"
            "1. Start mkusb and plug in your first drive (usb)\n\n"
            "2. - Select 'Yes' and 'Ok' to start the process\n" \
            "   - Select 'Install (make a boot device)\n" \
            "   - Select 'Persistent live - only Debian and Ubuntu'\n" \
            "   - Select dus - persistent"
            "   - Choose your custom ISO\n" \
            "   - Select your USB drive. Double check the target device. All data in the selected drive will be lost!\n" \
            "   - Select 'upefi'\n" \
            "   - Select space for the persistence. You can keep at at default\n" \
            "   - Check if the right drives are used. Then start the process with 'Go'\n\n"
            "3. Wait until your first drive is persistent. This will take a while. \n\n"
            "4. Note that this is only one drive, when MKUsb is finished, you can check your first drive first, to make sure your exam works. \nOr you may proceed to the next step: Writing this System to all of your USB drives"
        )

        instruction_label = QLabel(instructions)
        instruction_label.setWordWrap(True)

        layout.addWidget(instruction_label)

        self.continue_btn = QPushButton("Continue when created the first persistent USB Sticks")
        self.continue_btn.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(7))
        layout.addWidget(self.continue_btn)

        self.setLayout(layout)

class DistributeIsoPage(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        self.setLayout(QVBoxLayout())
        self.available_devices = []
        self.usb_checkboxes = []

        self.layout().addWidget(QLabel("Choose your persistent USB, to copy to the rest"))

        self.persisted_dropdown = QComboBox()
        self.persisted_dropdown.currentIndexChanged.connect(self.update_device_list)
        self.layout().addWidget(self.persisted_dropdown)

        self.device_group = QGroupBox("Available USB drives")
        self.device_layout = QVBoxLayout()
        self.device_group.setLayout(self.device_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.device_group)
        self.layout().addWidget(scroll)

        self.copy_button = QPushButton("Copy to all selected Sticks")
        self.copy_button.setVisible(False)
        self.copy_button.clicked.connect(self.confirm_and_copy)
        self.layout().addWidget(self.copy_button)

        self.load_usb_devices()

    def load_usb_devices(self):
        try:
            result = subprocess.run(
                ["lsblk", "-o", "NAME,MODEL,SIZE,TRAN,TYPE,MOUNTPOINT", "-J"],
                capture_output=True, text=True, check=True
            )
            data = json.loads(result.stdout)
            self.available_devices = []

            for dev in data.get("blockdevices", []):
                if dev.get("tran") == "usb" and dev.get("type") == "disk":
                    name = dev["name"]
                    model = dev.get("model", "Unbekannt")
                    size = dev.get("size", "?")
                    label = f"{name} ({model}, {size})"
                    self.available_devices.append((label, name))

            self.persisted_dropdown.clear()
            for label, _ in self.available_devices:
                self.persisted_dropdown.addItem(label)

            self.update_device_list()

        except Exception as e:
            QMessageBox.critical(self, "Fehler beim Laden", str(e))

    def update_device_list(self):
        for i in reversed(range(self.device_layout.count())):
            widget = self.device_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        self.usb_checkboxes = []

        selected_index = self.persisted_dropdown.currentIndex()
        if selected_index == -1:
            self.copy_button.setVisible(False)
            return

        persisted_label, persisted_name = self.available_devices[selected_index]

        for i, (label, name) in enumerate(self.available_devices):
            if i == selected_index:
                continue
            cb = QCheckBox(label)
            cb.device_name = name
            self.device_layout.addWidget(cb)
            self.usb_checkboxes.append(cb)

        self.copy_button.setVisible(True)

    def confirm_and_copy(self):
        selected_targets = [cb.device_name for cb in self.usb_checkboxes if cb.isChecked()]
        if not selected_targets:
            QMessageBox.warning(self, "Nothing selected", "Please choose at least one drive")
            return

        persisted_index = self.persisted_dropdown.currentIndex()
        if persisted_index == -1:
            QMessageBox.warning(self, "Fehler", "No persistent stick is selected")
            return
        _, source_dev = self.available_devices[persisted_index]
        
        copy_list = "\n".join(
            f"/dev/{dev}\n" for dev in selected_targets
        )

        confirm = QMessageBox.question(
            self, "Attention!",
            f"Attention! The following drives will be overwritten:\n\n{copy_list}\n\nContinue?",
            QMessageBox.Cancel | QMessageBox.Ok
        )
        if confirm != QMessageBox.Ok:
            return

        try:
            for dev in selected_targets:
                QMessageBox.information(self, "Copy", f"Copy from /dev/{source_dev} to /dev/{dev}...")
                cmd = ["sudo", "dd", f"if=/dev/{source_dev}", f"of=/dev/{dev}", "bs=4M", "status=progress", "conv=sync,noerror"]
                process = subprocess.run(cmd, check=True)

            QMessageBox.information(self, "Success", "You can now detach the drives")
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(self, "Error", f"Error when copying: /dev/{dev}:\n{str(e)}")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Exam Tool")
        self.resize(1500, 1500)

        self.stacked_widget = QStackedWidget()

        self.pages = [
            CheckDependenciesPage(self.stacked_widget),  # Index 0: New check page
            HomePage(self.stacked_widget),               # Index 1
            CreateExamPage(self.stacked_widget),         # Index 2
            ScriptPage(self.stacked_widget),             # Index 3
            CubicPage(self.stacked_widget),              # Index 4
            MkusbInstructionPage(self.stacked_widget),   # Index 5
            ReadExamPage(),                              # Index 6
            DistributeIsoPage(self.stacked_widget)       # Index 7
        ]

        for page in self.pages:
            self.stacked_widget.addWidget(page)

        self.setCentralWidget(self.stacked_widget)

class ReadExamPage(QWidget):
    def __init__(self):
        super().__init__()
        self.usb_checkboxes = []
        self.show_all_devices = False 

        layout = QVBoxLayout()
        self.setLayout(layout)

        self.load_usb_button = QPushButton("USB-Geräte laden")
        self.load_usb_button.clicked.connect(self.load_usb_devices)
        layout.addWidget(self.load_usb_button)

        self.show_all_button = QPushButton("Alle USB-Geräte anzeigen")
        self.show_all_button.clicked.connect(self.toggle_show_all_devices)
        layout.addWidget(self.show_all_button)

        self.device_group = QGroupBox("Verfügbare USB-Geräte")
        self.device_layout = QVBoxLayout()
        self.device_group.setLayout(self.device_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.device_group)
        layout.addWidget(scroll)

        self.read_button = QPushButton("Einlesen")
        self.read_button.clicked.connect(self.read_from_selected_usb)
        layout.addWidget(self.read_button)

        self.status_label = QLabel("")
        layout.addWidget(self.status_label)

        self.load_usb_devices()

    def toggle_show_all_devices(self):
        self.show_all_devices = not self.show_all_devices
        if self.show_all_devices:
            self.show_all_button.setText("Nur Geräte mit CustomFiles anzeigen")
        else:
            self.show_all_button.setText("Alle USB-Geräte anzeigen")
        self.load_usb_devices()

    def load_usb_devices(self):
        def has_customfiles_folder(mountpoint):
            for root, dirs, files in os.walk(mountpoint):
                if "CustomFiles" in dirs:
                    return True
            return False

        for i in reversed(range(self.device_layout.count())):
            widget = self.device_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        self.usb_checkboxes = []

        try:
            result = subprocess.run(
                ["lsblk", "-o", "NAME,MODEL,TRAN,SIZE,TYPE,MOUNTPOINT", "-J"],
                capture_output=True, text=True, check=True
            )
            devices = json.loads(result.stdout).get("blockdevices", [])

            for dev in devices:
                if dev.get("tran") == "usb" and dev.get("type") == "disk":
                    mountpoints = []
                    partitions = dev.get("children", [])
                    for part in partitions:
                        mp = part.get("mountpoint")
                        if mp:
                            mountpoints.append(mp)

                    has_custom = any(has_customfiles_folder(mp) for mp in mountpoints)

                    if self.show_all_devices or has_custom:
                        label = f"{dev['name']} ({dev.get('model', 'Unbekannt')})"
                        checkbox = QCheckBox(label)
                        checkbox.device_mountpoints = mountpoints
                        self.device_layout.addWidget(checkbox)
                        self.usb_checkboxes.append(checkbox)

            if not self.usb_checkboxes:
                self.device_layout.addWidget(QLabel("Keine passenden USB-Geräte gefunden."))

        except Exception as e:
            self.device_layout.addWidget(QLabel(f"Fehler beim Laden: {e}"))

    def read_from_selected_usb(self):
        readin_dir = os.path.join(os.path.expanduser("~"), "Downloads", "ReadInFiles")
        os.makedirs(readin_dir, exist_ok=True)

        def _sanitize(s: str) -> str:
            s = s.strip().replace(" ", "_")
            return "".join(ch for ch in s if ch.isalnum() or ch in ("_", "-", ".")) or "Unbekannt"

        found_folders = 0

        for cb in self.usb_checkboxes:
            if cb.isChecked():
                for usb_mount in cb.device_mountpoints:
                    for root, dirs, files in os.walk(usb_mount):
                        if "CustomFiles" in dirs:
                            source_path = os.path.join(root, "CustomFiles")
                            info_path = os.path.join(source_path, "student_info.txt")

                            matrikelnummer = "Unbekannt"
                            name = "Unbekannt"

                            if os.path.exists(info_path):
                                try:
                                    with open(info_path, "r", encoding="utf-8") as f:
                                        for line in f:
                                            if line.startswith("Name:"):
                                                name = line.split(":", 1)[1].strip()
                                            elif line.startswith("Matrikelnummer:"):
                                                matrikelnummer = line.split(":", 1)[1].strip()
                                except Exception as e:
                                    print(f"Fehler beim Lesen der student_info.txt: {e}")

                            folder_name = f"{_sanitize(name)}_{_sanitize(matrikelnummer)}"
                            dest_dir = os.path.join(readin_dir, folder_name)
                            os.makedirs(dest_dir, exist_ok=True)

                            try:
                                if shutil.which("rsync"):
                                    subprocess.run(
                                        ["rsync", "-a", f"{source_path}/", dest_dir],
                                        check=True
                                    )
                                else:
                                    for r2, d2, f2 in os.walk(source_path):
                                        rel = os.path.relpath(r2, source_path)
                                        target_root = os.path.join(dest_dir, rel) if rel != "." else dest_dir
                                        os.makedirs(target_root, exist_ok=True)
                                        for file in f2:
                                            shutil.copy2(os.path.join(r2, file), os.path.join(target_root, file))
                                found_folders += 1
                            except subprocess.CalledProcessError as e:
                                print(f"Fehler beim Kopieren von {source_path}: {e}")
                            except Exception as e:
                                print(f"Fehler beim Kopieren von {source_path}: {e}")

        if found_folders:
            self.status_label.setText(f"{found_folders} CustomFiles-Ordner erfolgreich nach ~/Downloads/ReadInFiles kopiert.")
        else:
            self.status_label.setText("Keine CustomFiles-Ordner gefunden.")

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()