from app import app

if __name__ == "__main__":
    app.run()



#gunicorn --worker-tmp-dir /dev/shm app:app