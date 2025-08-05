from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return "SolaceDex communicating with render service!✅"

#Optional: this is only for running locally, not used by gunicorn! (Keep for testing!)
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)