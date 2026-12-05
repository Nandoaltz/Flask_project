from app import app_init

app = app_init()

if __name__ == '__main__':
    app.run('0.0.0.0',9090,True)