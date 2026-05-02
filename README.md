# Kraken Coding 

## Kraken Coding is a web-application for collaborative coding. 
### Have you ever wanted to code with your friend in real time? With this project you can do it easily.
You can also:
- Save your documents in any coding language you want.
- Create private rooms so only you can choose who will be able to join.

### [Try it out!](http://194.87.201.208/)
## Development Setup

1. Clone the Repository

```bash
git clone https://gitlab.informatics.ru/2024-2025/ya/s101/final
cd final
```

2. Python Backend Setup \
Create and activate virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

Install Python dependencies
```bash
pip install -r requirements.txt
```

Configure environment variables \
Create .env file:
```bash
cp .env.example .env
```

Add secret key
```bash
SECRET_KEY=your-development-secret-key
```
Apply migrations
```bash
python manage.py migrate
```
3. Node.js WebSocket Server Setup \
Install Node dependencies
```bash
cd server
npm install
```
4. Run Development Servers \
 Terminal 1: Django
```bash
python manage.py runserver
```
Terminal 2: WebSocket Server
```bash
cd server
node server.js
```
### Now the applicaition is running and can be accessed through web-interface
## License

[MIT](https://choosealicense.com/licenses/mit/)