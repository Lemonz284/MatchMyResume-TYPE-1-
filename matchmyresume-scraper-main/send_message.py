import os
from twilio.rest import Client

# Twilio credentials (set these as environment variables)
account_sid = os.environ.get('TWILIO_ACCOUNT_SID', '')
auth_token = os.environ.get('TWILIO_AUTH_TOKEN', '')
client = Client(account_sid, auth_token)

body_message = """
Here's the resume to apply to the ConversAI Labs internship. Please check it out!

Role: Full Stack Development,
Type: Work from home,
Stipend: ₹ 15,000 - 15,001 /month
Link to apply: https://internshala.com/internship/detail/work-from-home-full-stack-development-internship-at-conversailabs1745667143
"""

# Sending the message
message = client.messages.create(
    from_='whatsapp:+19522486620',  
    body=body_message,
    media_url=['https://5414-2a09-bac5-3f14-1a8c-00-2a5-f0.ngrok-free.app/resumes/resume_ConversAIlabs.pdf'],  # URL of the attachment
    to='whatsapp:+919899004405'
)

print(message.sid)
