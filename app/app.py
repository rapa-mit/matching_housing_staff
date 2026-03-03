from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

from flask_httpauth import HTTPDigestAuth

import os
import random
import string
import pandas as pd

# Use PuLP instead of Gurobi (free, open-source)
try:
	from src.model_pulp import main as solver_main
	SOLVER_NAME = "PuLP/CBC"
except ImportError:
	try:
		from src.model_gurobi import main as solver_main
		SOLVER_NAME = "Gurobi"
	except ImportError:
		print("ERROR: No solver available. Install PuLP or Gurobi.")
		raise

from src.utils import *

#from ast import literal_eval


app = Flask(__name__)
CORS(app)


app.config['SECRET_KEY'] = 'salo'
auth = HTTPDigestAuth()


pd.set_option('display.width', 1000)
pd.set_option('colheader_justify', 'center')


# On Bluemix, get the port number from the environment variable PORT
# When running this app on the local machine, default the port to 8000
port = int(os.getenv('PORT', 8000))

BASE_URL = "http://0.0.0.0:8080"

app.config['FILE_UPLOADS'] = "static/file_uploads/"


users = {
    "salo": "1234",
    "raul": "sigosiendoelrey"
}



def gen_error(msg):
    return {
        "status": "error",
        "msg": msg
    }


def random_string(length=10):
    """Generate a random string of fixed length """
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(length))



@auth.get_password
def get_pw(username):
    if username in users:
        return users.get(username)
    return None

@app.route('/')
@auth.login_required
def index():
    return render_template('index.html', analytic=False, code=None)



@app.route('/_seeResult', methods=['GET', 'POST'])
def _seeResult():
    df = pd.read_csv('static/file_uploads/result.csv')
    df = df[['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']]
    df = df.sort_values(by='House')
    return jsonify({'result' : df.to_html(index=False, classes='mystyle')})


@auth.login_required
@app.route('/display-analytic/<code>', methods=['GET'])
def analytic_get(code):
    return render_template('index.html', analytic=True, code=code)



@app.route('/uploadFile', methods=['GET', 'POST'])
def uploadFile():
    if request.method == 'POST':
        print(request.args.get('staff'))
      # upload file flask
        f = request.files.get('fname_house')
        g = request.files.get('fname_candidates')
        lamb=0.1
        lamb = float(lamb)
        # Extracting uploaded file name
        data_filename_g = secure_filename(g.filename)
        data_filename_f = secure_filename(f.filename)
        filepath_g = os.path.join(app.config['FILE_UPLOADS'], g.filename)
        filepath_f = os.path.join(app.config['FILE_UPLOADS'], f.filename)
        g.save(os.path.join(app.config['FILE_UPLOADS'], 'house_pref.csv'))
        f.save(os.path.join(app.config['FILE_UPLOADS'], 'candidate_pref.csv'))
        
        # SOLVE PROBLEM
        solver_main(filepath_f, filepath_g, lamb)
        df = pd.read_csv('static/file_uploads/result.csv')
        df = df[['House', 'Candidate', 'Tier', 'Rank House-Candidate', 'Rank Candidate-House']]
        df = df.sort_values(by='House')
        #return render_template('index2.html', analytic=True, code=code)
        return jsonify({'result' : df.to_html(index=False, classes='mystyle'), 'solver': SOLVER_NAME})

@app.route('/resolveLambda', methods=['GET', 'POST'])
def resolveLambda():
    lamb = request.args['slider_val']
    #print(lamb)
    #lamb=request.form['lambda']
    lamb = float(lamb)
    # SOLVE PROBLEM
    filepath_f = 'static/file_uploads/house_pref.csv'
    filepath_g = 'static/file_uploads/candidate_pref.csv'
    solver_main(filepath_f, filepath_g, lamb)
    df = pd.read_csv('static/file_uploads/result.csv')
    df = df[['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']]
    df = df.sort_values(by='House')
    return jsonify({'result' : df.to_html(index=False, classes='mystyle')})
    #return jsonify({'result': 'error'})
        
        #return render_template('index.html',  tables=[df.to_html(classes='data')], titles=df.columns.values, results_successful=True)
    #return render_template("index.html")
        



@app.route('/seeResult', methods=['GET', 'POST'])
def seeResult():
    df = pd.read_csv('static/file_uploads/result.csv')
    df = df[['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']]
    return 'Hola'
    #return render_template('index.html',  tables=[df.to_html(classes='data')], titles=df.columns.values,   results_successful=True)





@app.route('/downloadResult', methods=['GET', 'POST']) # this is a job for GET, not POST
def plot_csv():
    return send_file(
        'static/file_uploads/result.csv',
        mimetype='text/csv',
        download_name='Result.csv',
        as_attachment=True
    )


@app.route('/downloadExampleHouse', methods=['GET', 'POST']) # this is a job for GET, not POST
def downloadExampleHouse():
    return send_file(
        'static/file_uploads/a_house_pref.csv',
        mimetype='text/csv',
        download_name='House.csv',
        as_attachment=True
    )


@app.route('/downloadExampleStaff', methods=['GET', 'POST']) # this is a job for GET, not POST
def downloadExampleStaff():
    return send_file(
        'static/file_uploads/a_candidate_pref.csv',
        mimetype='text/csv',
        download_name='Staff.csv',
        as_attachment=True
    )


@app.route('/compute_distributions', methods=['POST'])
def compute_distributions():

    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        for required in ['ddnnf']:
            if required not in settings:
                return gen_error("Expected %s in the payload" % required)

        # Compile the stats
        total, counts = tr.compute_distributions(settings['ddnnf'])

        # Package it up
        return jsonify({
            'status': 'success',
            'data': {
                'total': total,
                'counts': counts
            }
        })

    else:
        return gen_error('Was expecting JSON')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=port, debug=True)
