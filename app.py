
from flask import Flask, request, jsonify
from functools import lru_cache

app = Flask(__name__)

EXCHANGE_RATES = {
    "USD": 1,
    "INR": 83,
    "EUR": 0.9
}

TAX_RATES = {
    "IN": 0.18,
    "US": 0.07,
    "EU": 0.2
}

@lru_cache(maxsize=1000)
def convert_currency(amount, from_cur, to_cur):
    return (amount / EXCHANGE_RATES[from_cur]) * EXCHANGE_RATES[to_cur]

@app.route('/convert', methods=['POST'])
def convert():
    data = request.json

    try:
        amount = float(data['amount'])
        from_cur = data['from_currency']
        to_cur = data['to_currency']
        region = data['region']

        if from_cur not in EXCHANGE_RATES or to_cur not in EXCHANGE_RATES:
            return jsonify({"error": "Unsupported currency"}), 400

        converted = convert_currency(amount, from_cur, to_cur)
        tax = converted * TAX_RATES.get(region, 0)
        final = round(converted + tax, 2)

        return jsonify({
            "original": amount,
            "converted": round(converted,2),
            "tax": round(tax,2),
            "final_price": final,
            "currency": to_cur
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
