// frontend/src/app/api/chat/[user_id]/route.ts
import { NextRequest } from 'next/server';

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ user_id: string }> }
) {
  try {
    const resolvedParams = await params;
    const { user_id } = resolvedParams;

    console.log('Received POST request for user:', user_id); // Debug log

    const body = await request.json();
    const { message, conversation_id } = body;

    // Get the token from headers
    const authHeader = request.headers.get('authorization');
    let token = null;
    if (authHeader && typeof authHeader === 'string') {
      token = authHeader.startsWith('Bearer ') ? authHeader.substring(7) : authHeader;
    }

    console.log('Forwarding to backend:', `${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/chat/${user_id}`); // Debug log

    // Forward the request to the backend
    const backendUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
    const response = await fetch(`${backendUrl}/api/v1/chat/${user_id}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
      body: JSON.stringify({ message, conversation_id }),
    });

    console.log('Backend response status:', response.status); // Debug log

    // Check if the response is JSON before parsing
    const contentType = response.headers.get('content-type');
    let data;

    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    } else {
      // If response is not JSON, try to get text
      const text = await response.text();
      data = { message: text };
    }

    return Response.json(data, {
      status: response.status,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  } catch (error) {
    console.error('Error in chat API route:', error);
    return Response.json(
      { error: 'Failed to process chat message', details: error instanceof Error ? error.message : String(error) },
      { status: 500 }
    );
  }
}

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ user_id: string }> }
) {
  try {
    const resolvedParams = await params;
    const { user_id } = resolvedParams;

    // Parse the URL to check if we're getting conversation history
    const url = new URL(request.url);
    const pathParts = url.pathname.split('/');
    const conversationIdIndex = pathParts.indexOf('conversations') + 1;
    const conversationId = conversationIdIndex < pathParts.length ? pathParts[conversationIdIndex] : null;

    // Get the token from headers
    const authHeader = request.headers.get('authorization');
    let token = null;
    if (authHeader && typeof authHeader === 'string') {
      token = authHeader.startsWith('Bearer ') ? authHeader.substring(7) : authHeader;
    }

    // Determine which endpoint to call based on URL structure
    const backendUrl = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
    let endpointUrl;
    if (conversationId) {
      endpointUrl = `${backendUrl}/api/v1/chat/${user_id}/conversations/${conversationId}`;
    } else {
      endpointUrl = `${backendUrl}/api/v1/chat/${user_id}/conversations`;
    }

    // Forward the request to the backend
    const response = await fetch(endpointUrl, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
      },
    });

    // Check if the response is JSON before parsing
    const contentType = response.headers.get('content-type');
    let data;

    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    } else {
      // If response is not JSON, try to get text
      const text = await response.text();
      data = { message: text };
    }

    return Response.json(data, {
      status: response.status,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  } catch (error) {
    console.error('Error in chat API route:', error);
    return Response.json(
      { error: 'Failed to get chat data' },
      { status: 500 }
    );
  }
}