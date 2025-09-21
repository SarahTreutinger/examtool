
# ExamTool

This Python software can be used to create a bootable USB drive with a custom Linux image, designed specifically for administering coding-focused exams.

## Preparation

⚠️ This software only runs correctly on **Linux**.  
Install: 
 [Cubic](https://launchpad.net/cubic) and [mkusb](https://help.ubuntu.com/community/mkusb)  
Get the [Ubuntu 24.04 Desktop ISO](https://ubuntu.com/download/desktop) and keep it ready. 

### What You Need
Prepare all exam data in advance (instructions and software dependencies)  
Have at least **one USB stick** available for writing the image.  

Currently, only **Geany**, **VS Code**, and **Python** are officially supported.  
If you need additional software, prepare the `apt install` commands in advance (to add to the script). Then boot the image before the exam and check if the software has all needed software.  
⚠️ If VS Code does not work, it is recommended to install **Geany** as a fallback.  

## Boot Menu Entry in Cubic 
If you add the `persistent` option in `grub.cfg`, you can also rename the boot menu entry.  
For example, you can change **Try or Install Ubuntu** to **Start Exam** for a cleaner look.

## Copy onto more USB Drives
The ExamTool provides a feature to clone the first created USB stick (made with mkusb) onto other available USB drives in the system using `dd`.  
This feature has been tested, but **not with a large number of USB sticks at once**.  

For larger deployments, it is recommended to use a dedicated **USB Flash Station** for faster and more reliable copying.

## Troubleshooting

### Python-Tool 

Sometimes the custom script does not load correctly.  
You will notice this if the script shows no commands after the line `== CUSTOM COMMANDS ==`.  
If this happens, check the ExamTool's files and verify that `custom-script.sh` actually contains the required commands.  

⚠️ **Note:** Be sure to write down the student password and **write down the admin password!**

### Mkusb
If mkusb shows an error and tells you that a cold boot is required (and refuses to write to the stick):  
1. Open mkusb again and choose **Restore device to standard** to reset the USB stick.  
2. Start mkusb again and repeat the flashing process.  
3. It should now work correctly.

### Booting from the drive 
If you see a terminal or an error or anything unusual when selecting the USB entry in the boot menu:  
Try selecting the **second** entry in the boot menu (with the same name).  
For unknown reasons, there are two entries of the same name, and only one will boot the system properly.

### Inside the custom image 
Booting from the USB drive can take a while — don't be discouraged if the following steps are slow:

- **Booting the system**  
- **Displaying available users**  
- **Logging into the student user**  
- **Shutting down the system**  

⚠️ **Note:** The first time you log into the student user, loading can take **up to 10 minutes**. Wait until the setup screen fully shows, then proceed. 

**Setup screen:**  
- Select the desired language (German, English, etc.)  
- Make sure **no internet connection** is selected  
- **Important:** Choose **“Try Ubuntu”** — **do NOT install!**  
- **Other setup screens:** Skip everything when prompted  

**Shutting Down**  
When shutting down, you will be prompted to remove the USB stick and press **Enter**.  
After pressing Enter, some systems may freeze.  
If this happens, simply power off the computer manually.  
The USB stick is already safe to remove and will not be damaged.
