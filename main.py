import csv
import time
import requests
from fintoc import Fintoc

api_key = "sk_test_YhFy_Ep7S6SpVHapPs6P_C6RDBb6Xd_rt6Kg7aCFa3Q"

client = Fintoc(
    api_key,
    jws_private_key="./private_key.pem"
)

TOTAL_AMOUNT = 500000000
MAX_TRANSFER_AMOUNT = 7000000
CURRENCY = "CLP"

# 1. Obtener cuenta Fintoc
accounts = client.v2.accounts.list()

account_id = None
root_account_number_id = None

for acc in accounts:
    account_id = acc.id
    root_account_number_id = acc.root_account_number_id
    print("Account ID:", account_id)
    print("Root account number ID:", root_account_number_id)

# 2. Fondear cuenta de prueba
url = "https://api.fintoc.com/v2/simulate/receive_transfer"
headers = {
     "Authorization": api_key,
     "Content-Type": "application/json"
 }
data = {
     "account_number_id": root_account_number_id,
     "amount": TOTAL_AMOUNT,
     "currency": CURRENCY
 }
response = requests.post(url, headers=headers, json=data)
print("Fondeo status:", response.status_code)
print("Fondeo response:", response.json())

# 3. Dividir monto total
def split_amount(total_amount):
    amounts = []

    while total_amount > 0:
        amount = min(total_amount, MAX_TRANSFER_AMOUNT)
        amounts.append(amount)
        total_amount -= amount

    return amounts

amounts = split_amount(TOTAL_AMOUNT)

print("Cantidad de transferencias:", len(amounts))
print("Total a transferir:", sum(amounts))

# 4. Crear transferencia
def create_transfer(amount, reference_id):
    transfer = client.v2.transfers.create(
        amount=amount,
        currency=CURRENCY,
        account_id=account_id,
        comment=f"Transferencia {reference_id}",
        reference_id=reference_id,
        counterparty={
            "account_number": "0987654321",
            "holder_id": "11111111-1",
            "holder_name": "Cliente Test",
            "institution_id": "cl_banco_estado"
        }
    )

    return transfer

# 5. Crear todas las transferencias
transfers = []

for i, amount in enumerate(amounts, start=144):
    reference_id = f"transfer-{i}"

    try:
        transfer = create_transfer(amount, reference_id)

        print(f"Transferencia {i} creada:")
        print(transfer.id, transfer.status, transfer.amount)

        transfers.append({
            "id": transfer.id,
            "reference_id": reference_id,
            "amount": transfer.amount,
            "currency": CURRENCY,
            "status": transfer.status,
            "error": ""
        })

        time.sleep(0.5)

    except Exception as e:
        print(f"Error en transferencia {i}: {e}")

        transfers.append({
            "id": "",
            "reference_id": reference_id,
            "amount": amount,
            "currency": CURRENCY,
            "status": "error",
            "error": str(e)
        })

# 6. Guardar reporte CSV
with open("reporte_transferencias.csv", "w", newline="") as file:
    fieldnames = ["id", "reference_id", "amount", "currency", "status", "error"]
    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(transfers)

print("Reporte generado: reporte_transferencias.csv")
print("Total transferencias intentadas:", len(transfers))
print("Monto total procesado:", sum(t["amount"] for t in transfers))

