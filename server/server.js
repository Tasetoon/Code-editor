const express = require('express');
const url = require('url');
const querystring = require('querystring');
const http = require('http');
const WebSocket = require('ws');
const cors = require('cors');

const app = express();
app.use(cors());
const server = http.createServer(app);
const wss = new WebSocket.Server({ server:server });

const axios = require('axios');
const { error } = require('console');
const API_URL = 'http:/194.87.201.208/api/';



const clients = new Map();


async function getDoc(room_id) {
    try {
        const response = await axios.get(`${API_URL}get_document/${room_id}/`);
        document = response.data.content
        console.log(response.data)
        
        return document;
    } catch (error) {
        console.error('API Error:', error.response?.data || error.message);
        return error.response
    }
}

async function SaveDoc(room_id, content) {
  try {
    const response = await axios({
      method: 'post',
      url: `${API_URL}save_document/`,
      data: {
        'content': content,
        'room_id': room_id
      },
      headers: {
        'Content-Type': 'application/json',
      }
    });

    return response.data;

  } catch (error) {
    if (error.response) {
      // The request was made and the server responded with error status
      console.error('Server responded with error:', error.response.status);
    } else if (error.request) {
      // The request was made but no response was received
      console.error('No response received:', error.request);
    } else {
      // Something happened in setting up the request
      console.error('Request setup error:', error.message);
    }
  }
}

async function getGuests(room_id) {
    try {
        const response = await axios.get(`${API_URL}get_guests/${room_id}/`);
        data = response.data
        
        return data;
    } catch (error) {
        console.error('API Error:', error.response?.data || error.message);
        return error.response
    }
}

async function addGuest(room_id, userdata) {
  try {
    const response = await axios({
      method: 'post',
      url: `${API_URL}add_guest/`,
      data: {
        'room_id': room_id,
        'name': userdata.name,
        'color': userdata.color,
        'position': userdata.position,
        'is_owner': userdata.is_owner

      },
      headers: {
        'Content-Type': 'application/json',
      }
    });

    return response.data;

  } catch (error) {
    if (error.response) {
      // The request was made and the server responded with error status
      console.error('Server responded with error:', error.response.status);
    } else if (error.request) {
      // The request was made but no response was received
      console.error('No response received:', error.request);
    } else {
      // Something happened in setting up the request
      console.error('Request setup error:', error.message);
    }
  }
}

async function putGuest(name, room_id, new_position) {
    try {
        const response = await axios({
        method: 'put',
        url: `${API_URL}update_position/${name}/`,
        data: {
          'position': new_position,
          'room_id': room_id,
        },
        headers: {
          'Content-Type': 'application/json',
        }
      });
      return response.data
    } catch (error) {
        console.error('API Error:', new_position);
        return error.response
    }
}

async function deleteGuest(name, room_id) {
    try {
        const response = await axios({
        method: 'delete',
        url: `${API_URL}delete_guest/${name}/`,
        data: {
          'room_id': room_id,
        },
        headers: {
          'Content-Type': 'application/json',
        }
      });
      return response.data
    } catch (error) {
        console.error('API Error:', name);
        return error.response
    }
}

wss.on('connection', (ws, request) => {
  const parsedUrl = url.parse(request.url);
  const queryParams = querystring.parse(parsedUrl.query);

  const room_id = parseInt(queryParams['room_id'])
  const username = queryParams['username']
  const color = queryParams['color']

  ws.on('message', (message) => {

    try {
      const data = JSON.parse(message);
      clients.set(ws, username);

      if (data.type === 'init') {
        is_owner = data.is_owner

        getGuests(room_id).then(result => {
          const guests_data = Array.isArray(result?.guests_data) ? result.guests_data : [];

          const userExists = guests_data.some(guest => guest.name === username);

           if (!userExists) {
            addGuest(room_id, {
                'name': username,
                'color': color,
                'is_owner': is_owner
            }).then(() => {
                broadcastToRoom(room_id, {
                    type: 'user_connect',
                    room_id: room_id,
                    senderId: username,
                    userColor: color
                });
            });
          }

           getDoc(room_id).then(result => {
            const cleanResult = {
                content: result.content,
            };

            ws.send(JSON.stringify({
              type: 'init',
              data: result  ,
              room_id: room_id,
              guests: guests_data,
              userId: username,
              userColor: color,
              is_owner: is_owner
            }));
          });
        });
      
      }
      if (data.type === 'update') {
        position = data.position
        userId = data.userId
        user_color = data.user_color
        content = data.content

        putGuest(userId, room_id, {'line': position.line, 'ch': position.ch}).then(() => {
          broadcastToRoom({
            type: 'update',
            room_id: room_id,
            content: content,
            update_username: userId,
            update_color: user_color,
            update_position: position
          })
        })

        
          
          
          SaveDoc(room_id, content)
        
      }

    } catch (error) {
      console.error('Error parsing message:', error);
    }
  });

  // Clean up on disconnect
  ws.on('close', () => {
  // 1. First remove from local clients tracking
  clients.delete(ws);

  // 2. Then attempt to delete from database
  deleteGuest(username, room_id)
    .then(result => {
      if (!result) {
        console.error('No response received from deleteGuest');
        return;
      }

      if (result.status === "success") {
        console.log('Successfully deleted', username);
        
        // 3. Broadcast disconnection after successful deletion
        broadcastToRoom({
          type: 'user_disconnect',
          room_id: room_id,
          userId: username
        });

      } else {
        console.error('Failed to delete guest:', result.message || 'Unknown error');
      }
    })
    .catch(error => {
      console.error('Error in deleteGuest:', {
        message: error.message,
        stack: error.stack
      });
      
      // Still broadcast disconnection even if DB deletion fails
      broadcastToRoom({
        type: 'user_disconnect',
        room_id: room_id,
        userId: username,
        error: 'Failed to clean up guest record'
      });
    });
});
});

function broadcastToRoom(message) {
    wss.clients.forEach(client => {
        if (client.readyState === WebSocket.OPEN) {
            client.send(JSON.stringify(message));
        }
    });
}

const PORT = 5000;
server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});
