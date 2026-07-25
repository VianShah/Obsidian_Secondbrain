import re
import sys
import smtplib
import dns.resolver

def check_email(email):
    try:
        domain = email.split('@')[1]
    except IndexError:
        return 'Invalid format'
    
    try:
        # Get MX record
        records = dns.resolver.resolve(domain, 'MX')
        mxRecord = str(records[0].exchange)
    except Exception as e:
        return f'No MX record ({e})'
    
    try:
        # Connect to SMTP server
        server = smtplib.SMTP(timeout=5)
        server.set_debuglevel(0)
        server.connect(mxRecord)
        server.helo(server.local_hostname)
        server.mail('hello@predixion.ai') # Replace with your real domain if they block default
        code, message = server.rcpt(str(email))
        server.quit()
        if code == 250:
            return 'Valid'
        else:
            return f'Invalid (SMTP code {code})'
    except Exception as e:
        return f'Error connecting to MX ({e})'

def verify_file(filepath):
    print(f"Reading {filepath} for emails to verify...")
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract emails using regex
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    emails = list(set(re.findall(email_pattern, content)))
    
    if not emails:
        print("No emails found.")
        return

    print(f"Found {len(emails)} unique emails. Verifying...\n")
    
    for email in emails:
        status = check_email(email)
        print(f"[{status}] {email}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python verify_emails.py <path_to_markdown_file>")
    else:
        verify_file(sys.argv[1])
