from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from editor.models import Document, Guest, Room
from .serializers import UserSerializer
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
import json, datetime

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class PingView(APIView):
    def get(self, request):
        return Response({
            'status': 'success',
            'message': 'API is operational',
            'timestamp': datetime.datetime.now().isoformat(),
        }, status=200)

class DocumentView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, room_id):
        try:
            document = Document.objects.filter(room=room_id).first()
                
            if not document:
                document = Document.objects.create(
                    content='Write your code here...',
                    room_id=room_id
                )
                
            return JsonResponse({
                'status': 'success',
                'document_id': document.id,
                'content': document.content,
                'created_at': document.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        except Exception as e:
            return JsonResponse(
                {'status': 'error', 'message': 'Document not found'},
                status=500
            )
        
    def post(self, request):
        try:
            content = request.data.get('content', '').strip()
            room_id = request.data.get('room_id', '')
            
            document = Document.objects.filter(room_id=room_id).first()
            if document:
                document.content = content
                document.save()
                created = False
            else:
                document = Document.objects.create(
                    content=content,
                    room_id=room_id,
                    created_at=datetime.datetime.now()
                )
                created = True
            if created:
                return Response({
                    'status': 'success',
                    'room_id': room_id,
                    'message': 'Document saved successfully',
                    'created_at': document.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            else:
                return Response({
                    'status': 'success',
                    'room_id': room_id,
                    'message': 'Document updated successfully',
                    'updated_at': datetime.datetime.now()
                })

        except Exception as e:
            return Response(
                {'status': 'error', 'message': 'couldn`t save content'},
                status=500
            )
        
class GuestView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, room_id):
        try:
            guests = Guest.objects.filter(room_id=room_id)
            if guests:
                guests_data = [{
                    'name': guest.name,
                    'position': {'line': guest.line, 'ch': guest.ch},
                    'room_id': guest.room_id,
                    'color': guest.color,
                    'is_owner': guest.is_owner
                } for guest in guests]

                return Response(
                    {
                    'status': 'success',
                    'guests_data' : guests_data,
                    },
                    status=200
                )
            
            else:
                return Response(
                    {
                    'status': 'success',
                    'guests_data' : [],
                    },
                    status=201
                )
        except Exception as e:
            return Response(
                {'status': 'error', 'message': 'couldn`t get guests'},
                status=500
            )


    def post(self, request, *args, **kwargs):
        data = request.data
        name = data.get('name')
        room_id = data.get('room_id')
        color = data.get('color')
        position = data.get('position', {'line': 0, 'ch': 0})
        is_owner = data.get('is_owner', False)

        try:
            room = Room.objects.get(id=room_id)
            
        except Room.DoesNotExist:
            return Response(
                {'error': f'Room with id {room_id} does not exist'},
                status=400
            )
        
        if not name or not room_id or not color:
            return Response(
                {'error': 'Name, room_id and color are required'},
                status=400
            )
            
        guest, created = Guest.objects.get_or_create(
            name=name,
            room_id=room_id,
            color=color,
            line=position['line'],
            ch = position['ch'],
            is_owner = is_owner
        )
        
        if not created:
            return Response(
                {'error': 'Guest with this name already exists in room'},
                status=409
            )
            
        return Response({
            'status': 'success',
            'guest': {
                'name': guest.name,
                'color': guest.color,
                'position': {'line': guest.line, 'ch': guest.ch},
                'room_id': guest.room_id,
                'is_owner': guest.is_owner
            }
        }, status=201)

    def put(self, request, name):
        position = request.data.get('position')
        room_id = request.data.get('room_id')

        if not name:
            return Response(
                {'error': 'Name is required'},
                status=400
            )
        
        if not position or not room_id:
            return Response(
                {'error': 'Position, room_id data is required'},
                status=400
            )
        
        guest = get_object_or_404(Guest, name=name, room_id=room_id)
        guest.ch = position['ch']
        guest.line = position['line']

        guest.save()
        
        return Response({
            'status': 'success',
            'message': f'Position updated for {name}',
            'new_position': position
        }, status=200)

    def delete(self, request, name=None):
        room_id = request.data.get('room_id')

        if not name:
            return Response(
                {'error': 'Name is required'},
                status=400
            )

        if not room_id:
            return Response(
                {'error': 'Room_id data is required'},
                status=400
            )
        

        guest = get_object_or_404(Guest, name=name, room_id=room_id)
        guest.delete()
        return Response(
            {'status': 'success', 'message': f'Guest {name} deleted'},
            status=204
        )

        
    
        
