from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from .models import Room, Document, Guest
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import logout, login, authenticate
from django.contrib.auth.decorators import login_required
import uuid, datetime, json, random


import logging

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('py_log.log'),
        logging.StreamHandler()
    ]
)


def index_page(request):
    logger.info("Index page accessed")
    return render(request, 'index.html')


@login_required
def rooms_list(request):
    logger.info(f"User {request.user.username} accessed rooms list")
    user_rooms = Room.objects.filter(owner=request.user)
    return render(request, 'rooms_list.html', {'user_rooms': user_rooms})

def delete_room(request, room_id):
    room = Room.objects.filter(id=room_id)
    if room:
        room.delete()
        return redirect('/rooms_list', status=200)
    else:
        return redirect('/rooms_list', status=400)
    
def create_room(request):
    new_room_id = generate_room_id()
    room = Room.objects.create(
        owner=request.user,
        room_id=new_room_id
    )
    logger.info(f"User {request.user.username} created new room with ID: {new_room_id}")
    return redirect('room_view', room_id=new_room_id)


def room_view(request, room_id):
    
    room = get_object_or_404(Room, room_id=room_id)

    guest = Guest.objects.filter(name=request.user.username, room_id=room.id).first()

    if not guest:
        color = f'hsl({random.random() * 360} 70% 50%)'
    else:
        color = guest.color

    is_owner = False
    if request.user.id == room.owner.id:
        is_owner = True

    if request.user.is_authenticated:
        username = request.user.username

    else:
        username = f'Guest {round(random.random()*1000)}'
        guest = Guest.objects.filter(name=username, room_id=room.id)

        while guest: 
            username = f'Guest {round(random.random()*1000)}'
            guest = Guest.objects.filter(name=username)

    logger.info(
        f"User {username} accessed room {room_id}")
    return render(request, 'room.html', {'room': room, 'username': username, 'color': color, 'is_owner': int(is_owner)})


def save_document(request):
    try:
        data = json.loads(request.body)
        content = data.get('content', '').strip()
        room_id = data.get('room_id', '')

        if not content:
            logger.warning(f"Attempt to save empty content in room {room_id}")
            return JsonResponse(
                {'status': 'error', 'message': 'Content cannot be empty'},
                status=400
            )

        document = Document.objects.filter(room_id=room_id)
        if document:
            document = document[0]
            document.content = content
            document.save()
            created = False
            logger.info(f"Document updated in room {room_id}")
        else:
            document = Document.objects.create(
                content=content,
                room_id=room_id,
                created_at=datetime.datetime.now()
            )
            created = True
            logger.info(f"New document created in room {room_id}")

        return JsonResponse({
            'status': 'success',
            'document_id': document.id,
            'created': created,
            'message': 'Document saved successfully',
            'created_at': document.created_at.strftime('%Y-%m-%d %H:%M:%S')
        })

    except Exception as e:
        logger.error(f"Error saving document in room {room_id}: {str(e)}")
        return JsonResponse(
            {'status': 'error', 'message': str(e)},
            status=500
        )


def download_code_document(request, room_id, format='txt'):
    try:
        document = get_object_or_404(Document, room=room_id)
        logger.info(f"Document downloaded from room {room_id} in {format} format")

        content_types = {
            'txt': 'text/plain',
            'py': 'text/x-python',
            'js': 'text/javascript',
            'json': 'application/json'
        }

        response = HttpResponse(document.content, content_type=content_types.get(format, 'text/plain'))
        response['Content-Disposition'] = f'attachment; filename="code_document_{room_id}.{format}"'
        response['Content-Length'] = len(document.content)
        response['Cache-Control'] = 'no-cache, must-revalidate'

        return response
    except Exception as e:
        logger.error(f"Error downloading document from room {room_id}: {str(e)}")
        raise


def register_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            new_user = authenticate(username=form.cleaned_data['username'],
                                    password=form.cleaned_data['password1'])
            login(request, new_user)
            logger.info(f"New user registered: {form.cleaned_data['username']}")
            return redirect("/")
        else:
            logger.warning(f"Registration failed with errors: {form.errors}")
    else:
        form = UserCreationForm()
    return render(request, "register.html", {"form": form})


def logout_view(request):
    if request.user.is_authenticated:
        logger.info(f"User {request.user.username} logged out")
    logout(request)
    return redirect("/")


def about_view(request):
    logger.info("About page accessed")
    return render(request, 'about.html')

def generate_room_id():
    return str(uuid.uuid4())
