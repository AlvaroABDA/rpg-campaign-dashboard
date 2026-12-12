from flask import Blueprint, render_template

muthur_bp = Blueprint('muthur', __name__)

@muthur_bp.route('/muthur')
def muthur():
    return render_template('muthur.html')

@muthur_bp.route('/terminal')
def terminal():
    return render_template('terminal.html')
