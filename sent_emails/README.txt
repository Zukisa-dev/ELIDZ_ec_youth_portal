This folder contains emails sent by the application when using file-based email backend.

To view password reset emails:
1. Look for files with timestamps in their names
2. Open the files in a text editor to see the email content
3. Copy the reset link from the email and use it in your browser

To send real emails via Gmail:
1. Update EMAIL_HOST_USER in core/settings.py with your Gmail address
2. Update EMAIL_HOST_PASSWORD with your Gmail App Password
3. Restart the server

The system will automatically switch to SMTP backend when credentials are configured.

