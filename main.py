# main.py

import time
import json
import sys
import logging
from pathlib import Path

# Importa os módulos que criamos
from bets_engine import fetch_odds, find_value_bets, find_surebets
from email_alerts import send_alert_email

# Configuração de Log: O systemd captura isso
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_config():
    """Carrega o arquivo config.json."""
    config_path = Path("config.json")
    if not config_path.exists():
        logging.critical("O arquivo de configuração 'config.json' não foi encontrado. Abortando.")
        sys.exit(1)
    
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        logging.critical(f"Erro ao carregar ou parsear config.json: {e}. Abortando.")
        sys.exit(1)

def run_polling_cycle(config):
    """Executa um ciclo completo de busca e alerta."""
    logging.info("Iniciando novo ciclo de polling...")
    
    # 1. Busca as odds
    odds_data = fetch_odds(config)
    if not odds_data:
        logging.warning("Nenhuma odd encontrada neste ciclo. Pulando.")
        return

    # 2. Encontra Value Bets
    value_alerts = find_value_bets(config, odds_data)
    if value_alerts:
        logging.info(f"🚨 {len(value_alerts)} Value Bets encontrados.")
        # Criar corpo do e-mail
        alert_body = "\n".join(str(a) for a in value_alerts)
        send_alert_email(config, "🚨 Value Bet Alert - Tênis IA", alert_body)

    # 3. Encontra Surebets
    surebet_alerts = find_surebets(config, odds_data)
    if surebet_alerts:
        logging.info(f"💰 {len(surebet_alerts)} Surebets encontrados.")
        alert_body = "\n".join(str(a) for a in surebet_alerts)
        send_alert_email(config, "💰 Surebet Alert - Tênis IA", alert_body)
    
    logging.info("Ciclo de polling concluído.")

def main():
    config = load_config()
    poll_seconds = config.get('poll_seconds', 300)
    
    logging.info(f"IA Tênis Alerta iniciada. Polling a cada {poll_seconds} segundos.")
    
    counter = 0
    try:
        while True:
            counter += 1
            logging.info(f"--- Ciclo #{counter} ---")
            run_polling_cycle(config)
            
            # Dorme antes do próximo ciclo
            time.sleep(poll_seconds)

    except KeyboardInterrupt:
        logging.info("Serviço interrompido manualmente.")
    except Exception as e:
        logging.critical(f"Erro fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()