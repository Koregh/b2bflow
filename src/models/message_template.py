from src.models.contact import Contact


def build_greeting(contact: Contact) -> str:
   return (
f"Olá, {contact.name}! Tudo bem? "
"Aqui é a equipe da b2bflow. Entramos em contato para compartilhar uma oportunidade que pode ser do seu interesse."
)
