from flask import Flask, render_template, request, send_file
import csv

app = Flask(__name__)

def gerar_csv(valor_aluguel, contrato_total, parcelas_contrato):
    valor_parcela_contrato = contrato_total / parcelas_contrato

    with open("parcelas_orcamento.csv", "w", newline="", encoding="utf-8") as arquivo:
        writer = csv.writer(arquivo)
        writer.writerow(["Parcela", "Aluguel (R$)", "Contrato (R$)", "Total do Mes (R$)"])

        for i in range(1, 13):
            contrato_mes = valor_parcela_contrato if i <= parcelas_contrato else 0
            total_mes = valor_aluguel + contrato_mes

            writer.writerow([
                i,
                f"{valor_aluguel:.2f}",
                f"{contrato_mes:.2f}",
                f"{total_mes:.2f}"
            ])

@app.route("/download")
def download_csv():
    return send_file(
        "parcelas_orcamento.csv",
        as_attachment=True,
        download_name="parcelas_orcamento.csv"
    )

def calcular_valor(tipo, quartos, garagem, vagas, tem_criancas):
    tipo = (tipo or "").lower()

    if tipo == "apartamento":
        valor = 700
        if quartos == 2:
            valor += 200
        if garagem:
            valor += 300
        if not tem_criancas:
            valor *= 0.95
        return valor

    if tipo == "casa":
        valor = 900
        if quartos == 2:
            valor += 250
        if garagem:
            valor += 300
        return valor

    if tipo == "estudio":
        valor = 1200
        if vagas >= 2:
            valor += 250
            if vagas > 2:
                valor += (vagas - 2) * 60
        return valor

    return None

@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    erro = None
    contrato_total = 2000
    parcela_contrato = None
    parcelas_contrato = None

    if request.method == "POST":
        try:
            tipo = request.form.get("tipo")
            quartos = int(request.form.get("quartos", "1"))
            garagem = request.form.get("garagem") == "on"
            vagas = int(request.form.get("vagas", "0"))
            tem_criancas = request.form.get("criancas") == "sim"
            parcelas_contrato = int(request.form.get("parcelas_contrato", "1"))

            if parcelas_contrato < 1:
                parcelas_contrato = 1
            if parcelas_contrato > 5:
                parcelas_contrato = 5

            valor = calcular_valor(tipo, quartos, garagem, vagas, tem_criancas)

            if valor is None:
                erro = "Tipo de imóvel inválido."
            else:
                parcela_contrato = contrato_total / parcelas_contrato
                resultado = round(valor, 2)
                gerar_csv(resultado, contrato_total, parcelas_contrato)

        except ValueError:
            erro = "Preencha os campos numéricos corretamente (quartos, vagas e parcelas do contrato)."

    return render_template(
        "index.html",
        resultado=resultado,
        erro=erro,
        contrato_total=contrato_total,
        parcelas_contrato=parcelas_contrato,
        parcela_contrato=parcela_contrato
    )

if __name__ == "__main__":
    app.run(debug=True)
