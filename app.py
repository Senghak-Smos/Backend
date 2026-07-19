from flask import Flask, request, jsonify
from flask_cors import CORS

from sympy import (
    symbols,
    Eq,
    solve,
    simplify,
    expand
)

from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

# =====================
# Flask Setup
# =====================

app = Flask(__name__)

CORS(app, resources={r"/*": {"origins": "*"}})


# =====================
# Symbol
# =====================

x = symbols("x")


# =====================
# Sympy Parser Config
# =====================

transformations = (
    standard_transformations
    + (
        implicit_multiplication_application,
        convert_xor,
    )
)


# =====================
# Calculator API
# =====================

@app.route("/calculate", methods=["POST"])
def calculate():

    try:

        data = request.get_json()

        if not data or "expression" not in data:
            return jsonify({
                "error": "Missing expression"
            }), 400


        expression = data["expression"].strip()


        if expression == "":
            return jsonify({
                "error": "Empty expression"
            }), 400



        # =====================
        # Equation
        # Example:
        # 2x+5=15
        # =====================

        if "=" in expression:


            left, right = expression.split("=", 1)


            left_expr = parse_expr(
                left,
                transformations=transformations
            )


            right_expr = parse_expr(
                right,
                transformations=transformations
            )


            equation = Eq(
                left_expr,
                right_expr
            )


            result = solve(
                equation,
                x
            )


            return jsonify({

                "type": "equation",

                "input": expression,

                "result": [
                    str(r)
                    for r in result
                ]

            })



        # =====================
        # Normal Expression
        # Example:
        # 2x+5x
        # =====================

        else:


            expr = parse_expr(
                expression,
                transformations=transformations
            )


            result = simplify(
                expand(expr)
            )


            return jsonify({

                "type": "expression",

                "input": expression,

                "result": str(result)

            })



    except Exception as e:


        return jsonify({

            "error": str(e)

        }), 400




# =====================
# Run Server
# =====================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )