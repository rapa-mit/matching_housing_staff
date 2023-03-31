from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

import os
import random
import string
import pandas as pd
from src.model_gurobi import main as guorbi_main
from src.utils import *

#from ast import literal_eval


app = Flask(__name__)
CORS(app)


pd.set_option('display.width', 1000)
pd.set_option('colheader_justify', 'center')


# On Bluemix, get the port number from the environment variable PORT
# When running this app on the local machine, default the port to 8000
port = int(os.getenv('PORT', 8000))

BASE_URL = "http://0.0.0.0:8080"

app.config['FILE_UPLOADS'] = "static/file_uploads/"

def gen_error(msg):
    return {
        "status": "error",
        "msg": msg
    }


def random_string(length=10):
    """Generate a random string of fixed length """
    letters = string.ascii_lowercase
    return ''.join(random.choice(letters) for i in range(length))


@app.route('/', methods=['GET'])
def api_get():
    return render_template('index.html', analytic=False, code=None)


@app.route('/_seeResult', methods=['GET', 'POST'])
def _seeResult():
    df = pd.read_csv('static/file_uploads/result.csv')
    df = df[['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']]
    df = df.sort_values(by='House')
    return jsonify({'result' : df.to_html(index=False, classes='mystyle')})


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
        guorbi_main(lamb)
        df = pd.read_csv('static/file_uploads/result.csv')
        df = df[['House', 'Candidate', 'H Tier', 'Rank D-C', 'Rank C-D']]
        df = df.sort_values(by='House')
        #return render_template('index2.html', analytic=True, code=code)
        return jsonify({'result' : df.to_html(index=False, classes='mystyle')})

@app.route('/resolveLambda', methods=['GET', 'POST'])
def resolveLambda():
    lamb = request.args['slider_val']
    #print(lamb)
    #lamb=request.form['lambda']
    lamb = float(lamb)
    # SOLVE PROBLEM
    guorbi_main(lamb)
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


@app.route('/load-data', methods=['GET','POST'])
def load_data():
    if request.method == 'POST':
        f = request.files['file']
        f.save(secure_filename(f.filename))
        return 'file uploaded successfully'

    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        if 'cache' in settings:
            dom = settings['cache']['domain']
            prob = settings['cache']['prob_id']
            num = settings['cache']['num_traces']
            traces = tr.load_cached_traces(dom, prob, num)

        elif 'traces' in settings:
            return gen_error("Cannot handle raw traces just yet.")

        else:
            return gen_error("Bad payload (should use either 'cache' or 'traces')")

        # Package it up
        return jsonify({
            'status': 'success',
            'data': traces
        })

    else:
        return gen_error('Was expecting JSON')


@app.route('/generate-analytic', methods=['POST'])
def generate_analytic():
    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        for required in ['encoding_config', 'traces', 'actions', 'fluents']:
            if required not in settings:
                return gen_error("Expected %s in the payload" % required)

        # Encode them via the settings
        cnf, amap, fmap, aux = tr.encode_traces(settings['traces'],
                                                settings['actions'],
                                                settings['fluents'],
                                                settings['encoding_config'])

        # Compile things
        ddnnf, stats, graph = tr.compile(cnf, aux, amap, fmap)

        code = random_string()

        # TODO: Generate the data required for displaying the analytic

        # Package it up
        return jsonify({
            'status': 'success',
            'text': BASE_URL+'/display-analytic/'+code
        })

    else:
        return gen_error('Was expecting JSON')


@app.route('/encode', methods=['POST'])
def encode():

    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        for required in ['encoding_config', 'traces', 'actions', 'fluents']:
            if required not in settings:
                return gen_error("Expected %s in the payload" % required)

        # Encode them via the settings
        cnf, amap, fmap, aux = tr.encode_traces(settings['traces'],
                                                settings['actions'],
                                                settings['fluents'],
                                                settings['encoding_config'])

        # Package it up
        return jsonify({
            'status': 'success',
            'data': {
                'cnf': cnf,
                'action_map': amap,
                'fluent_map': fmap,
                'aux_vars': aux
            }
        })

    else:
        return gen_error('Was expecting JSON')


@app.route('/compile', methods=['POST'])
def compile():

    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        for required in ['cnf', 'aux_vars', 'action_map', 'fluent_map']:
            if required not in settings:
                return gen_error("Expected %s in the payload" % required)

        # Compile things
        ddnnf, stats, graph = tr.compile(settings['cnf'],
                                         settings['aux_vars'],
                                         settings['action_map'],
                                         settings['fluent_map'])

        var_map = {v:k for k,v in settings['action_map'].items()}
        for k,v in settings['fluent_map'].items():
            var_map[v] = k

        # Package it up
        return jsonify({
            'status': 'success',
            'data': {
                'ddnnf': ddnnf,
                'stats': stats,
                'network': graph,
                'var_map': var_map
            }
        })

    else:
        return gen_error('Was expecting JSON')


@app.route('/condition', methods=['POST'])
def condition():

    if request.headers['Content-Type'] == 'application/json':

        settings = request.json

        for required in ['var_map', 'condition', 'ddnnf']:
            if required not in settings:
                return gen_error("Expected %s in the payload" % required)

        # Encode them via the settings
        ddnnf, graph = tr.condition(settings['condition'],
                                    settings['var_map'],
                                    settings['ddnnf'])

        # Package it up
        return jsonify({
            'status': 'success',
            'data': {
                'ddnnf': ddnnf,
                'network': graph
            }
        })

    else:
        return gen_error('Was expecting JSON')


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
