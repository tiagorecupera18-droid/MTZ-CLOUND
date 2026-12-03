
from decimal import Decimal
from database import Base, engine, SessionLocal
from models import BotProduct

Base.metadata.create_all(bind=engine)

products = [
    ("Bot de Ticket", "ticket", "Sistema completo de atendimento Discord.", "9.90",
     ["Tickets privados", "Categorias", "Transcrições", "Logs", "Botões de controle"]),
    ("Bot de Cargos", "cargos", "Gerenciamento de cargos.", "5.90",
     ["Cargos por botão", "Cargos automáticos", "Painel de seleção"]),
    ("Bot de Moderação", "moderacao", "Moderação de servidores Discord.", "9.90",
     ["Banimento", "Expulsão", "Avisos", "Anti-spam", "Logs"]),
    ("Bot de Boas-vindas", "boas-vindas", "Mensagens personalizadas.", "5.90",
     ["Embeds", "Mensagens de entrada", "Mensagens de saída"]),
    ("Bot de Economia", "economia", "Economia virtual para servidores.", "12.90",
     ["Moedas", "Loja virtual", "Ranking", "Recompensas"]),
    ("Bot de Música", "musica", "Reprodução de música.", "9.90",
     ["Fila", "Controles", "Comandos de reprodução"]),
    ("Bot de Logs", "logs", "Registro de atividades.", "5.90",
     ["Logs de mensagens", "Logs de membros", "Logs de alterações"]),
    ("Bot de Sugestões", "sugestoes", "Sistema de sugestões.", "4.90",
     ["Envio de sugestões", "Votação", "Painel administrativo"]),
    ("Bot de Sorteios", "sorteios", "Gerenciamento de sorteios.", "5.90",
     ["Sorteios", "Participação por botão", "Resultado automático"]),
    ("Bot de Verificação", "verificacao", "Proteção de entrada.", "7.90",
     ["Verificação por botão", "Cargo automático", "Controle de acesso"])
]


db = SessionLocal()

try:
    for name, slug, description, price, features in products:
        existing = db.query(BotProduct).filter(
            BotProduct.slug == slug
        ).first()

        if not existing:
            db.add(BotProduct(
                name=name,
                slug=slug,
                description=description,
                price=Decimal(price),
                billing_period="monthly",
                features=features,
                active=True
            ))

    db.commit()
    print("BOT STORE cadastrada com sucesso!")

finally:
    db.close()
