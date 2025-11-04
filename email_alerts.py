# email_alerts.py

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging

def send_alert_email(config, subject, body):
    """
    Envia um e-mail de alerta usando as configurações do config.json.
    Retorna True em caso de sucesso, False em caso de falha.
    """
    email_cfg = config['email']
    
    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = email_cfg["from_name"]
    message["To"] = email_cfg["to_email"]

    # Converte o corpo para texto simples
    part1 = MIMEText(body, "plain")
    message.attach(part1)

    context = ssl.create_default_context()
    
    try:
        logging.info(f"Tentando conectar ao SMTP em {email_cfg['smtp_host']}:{email_cfg['smtp_port']}...")
        with smtplib.SMTP(email_cfg["smtp_host"], email_cfg["smtp_port"]) as server:
            if email_cfg["use_starttls"]:
                server.starttls(context=context)
            
            server.login(email_cfg["username"], email_cfg["password"])
            server.sendmail(
                email_cfg["from_email"], email_cfg["to_email"], message.as_string()
            )
            logging.info(f"E-mail '{subject}' enviado com sucesso para {email_cfg['to_email']}.")
            return True
    except Exception as e:
        logging.error(f"Falha ao enviar e-mail: {e}")
        return False