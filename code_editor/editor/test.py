from django.test import TestCase
from django.contrib.auth.models import User
from .models import Guest, Room, Document
from django.db.utils import IntegrityError

class RoomModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password123")

    def test_room_creation(self):
        room = Room.objects.create(owner=self.user)
        self.assertIsNotNone(room.room_id)
        self.assertEqual(room.owner, self.user)
        self.assertEqual(Room.objects.count(), 1)


    def test_room_creation_with_unique_id(self):
        room1 = Room.objects.create(owner=self.user)
        room2 = Room.objects.create(owner=self.user)
        self.assertNotEqual(room1.room_id, room2.room_id)

    def test_room_creation_without_owner(self):
        with self.assertRaises(IntegrityError):
            Room.objects.create(owner=None)

    def test_room_creation_with_multiple_owners(self):
        user2 = User.objects.create_user(username="testuser2", password="password123")
        room1 = Room.objects.create(owner=self.user)
        room2 = Room.objects.create(owner=user2)

        self.assertNotEqual(room1.room_id, room2.room_id)
        self.assertEqual(room1.owner, self.user)
        self.assertEqual(room2.owner, user2)

    def test_room_creation_with_owner(self):
        room = Room.objects.create(owner=self.user)
        self.assertEqual(room.owner, self.user)
        self.assertIsNotNone(room.room_id)
        self.assertEqual(Room.objects.filter(owner=self.user).count(), 1)

    def test_room_creation_with_same_owner(self):
        room1 = Room.objects.create(owner=self.user)
        room2 = Room.objects.create(owner=self.user)
        self.assertEqual(room1.owner, room2.owner)
        self.assertNotEqual(room1.room_id, room2.room_id)

    def test_room_creation_without_required_field(self):
        with self.assertRaises(IntegrityError):
            Room.objects.create()

    def test_room_creation_with_auto_generated_id(self):
        room = Room.objects.create(owner=self.user)
        self.assertIsNotNone(room.room_id)
        self.assertEqual(len(room.room_id), 36)

    def test_room_creation_with_duplicate_room_id(self):
        room1 = Room.objects.create(owner=self.user)
        with self.assertRaises(IntegrityError):
            Room.objects.create(owner=self.user, room_id=room1.room_id)

    def test_room_creation_and_count(self):
        initial_count = Room.objects.count()
        Room.objects.create(owner=self.user)
        self.assertEqual(Room.objects.count(), initial_count + 1)

    def test_room_creation_with_auto_generated_id_is_unique(self):
        room1 = Room.objects.create(owner=self.user)
        room2 = Room.objects.create(owner=self.user)
        self.assertNotEqual(room1.room_id, room2.room_id)

class GuestModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password123")
        self.room = Room.objects.create(owner=self.user)

    def test_guest_creation(self):
        guest = Guest.objects.create(room=self.room, name="Guest1")
        self.assertEqual(guest.name, "Guest1")
        self.assertEqual(guest.room, self.room)
        self.assertEqual(Guest.objects.count(), 1)

    def test_guest_creation_with_name(self):
        guest = Guest.objects.create(room=self.room, name="Test Guest")
        self.assertEqual(guest.name, "Test Guest")
        self.assertEqual(guest.room, self.room)

    def test_guest_creation_with_valid_data(self):
        guest = Guest.objects.create(room=self.room, name="Valid Guest")
        self.assertEqual(guest.name, "Valid Guest")
        self.assertEqual(guest.room, self.room)

    def test_guest_creation_with_name_length_limit(self):
        guest = Guest.objects.create(room=self.room, name="A" * 20)
        self.assertEqual(guest.name, "A" * 20)

    def test_guest_creation_with_unique_name(self):
        guest1 = Guest.objects.create(room=self.room, name="UniqueName")
        guest2 = Guest.objects.create(room=self.room, name="AnotherUniqueName")

        self.assertNotEqual(guest1.name, guest2.name)

    def test_guest_creation_with_special_characters_in_name(self):
        guest = Guest.objects.create(room=self.room, name="Guest@123!")
        self.assertEqual(guest.name, "Guest@123!")

    def test_guest_creation_with_room(self):
        guest = Guest.objects.create(room=self.room, name="Guest1")
        self.assertEqual(guest.room, self.room)
        self.assertEqual(guest.name, "Guest1")

    def test_guest_creation_with_name_null(self):
        with self.assertRaises(IntegrityError):
            Guest.objects.create(room=self.room, name=None)

    def test_guest_creation_with_empty_name(self):
        Guest.objects.create(room=self.room, name="")

    def test_update_guest_name(self):
        guest = Guest.objects.create(room=self.room, name="OldName")
        guest.name = "NewName"
        guest.save()
        updated_guest = Guest.objects.get(id=guest.id)
        self.assertEqual(updated_guest.name, "NewName")

    def test_delete_guest(self):
        guest = Guest.objects.create(room=self.room, name="GuestToDelete")
        guest_id = guest.id
        guest.delete()
        with self.assertRaises(Guest.DoesNotExist):
            Guest.objects.get(id=guest_id)

class CodeDocumentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="password123")
        self.room = Room.objects.create(owner=self.user)

    def test_codocument_creation_with_valid_data(self):

        document = Document.objects.create(content="Some valid content", room=self.room)
        self.assertEqual(document.content, "Some valid content")

    def test_codocument_creation_without_room(self):
        with self.assertRaises(IntegrityError):
            document = Document.objects.create(content="This document has no associated room.")
            self.assertEqual(document.content, "This document has no associated room.")

    def test_codocument_content_update(self):
        document = Document.objects.create(content="Initial content", room=self.room)
        document.content = "Updated content"
        document.save()

        updated_document = Document.objects.get(id=document.id)
        self.assertEqual(updated_document.content, "Updated content")

    def test_codocument_creation_with_empty_content(self):
        document = Document.objects.create(content="", room=self.room)
        self.assertEqual(document.content, "")
        self.assertIsInstance(document, Document)

    def test_codocument_creation_with_no_content(self):
        with self.assertRaises(IntegrityError):
            document = Document.objects.create(content=None)
            self.assertIsNone(document.content)
            self.assertIsInstance(document, Document)

    def test_document_creation_with_invalid_content(self):
        invalid_content = "Invalid content with <script>alert('x')</script>"
        document = Document.objects.create(content=invalid_content, room=self.room)
        self.assertEqual(document.content, invalid_content)

    def test_document_creation_with_oversized_content(self):
        oversized_content = "A" * 1001
        document = Document.objects.create(content=oversized_content, room=self.room)
        self.assertEqual(len(document.content), 1001)

    def test_document_creation_with_special_characters_in_content(self):
        content_with_special_chars = 'Content with "quotes" and <tags>'
        document = Document.objects.create(content=content_with_special_chars, room=self.room)
        self.assertEqual(document.content, content_with_special_chars)
