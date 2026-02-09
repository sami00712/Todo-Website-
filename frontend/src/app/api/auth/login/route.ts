// frontend/src/app/api/auth/login/route.ts
import { NextRequest } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { email, password } = body;

    // Forward the request to the backend
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    // Check if the response is JSON before parsing
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      const data = await response.json();

      return Response.json(data, {
        status: response.status,
        headers: {
          'Content-Type': 'application/json',
        },
      });
    } else {
      // If response is not JSON, try to get text and return as error
      const text = await response.text();
      console.error('Non-JSON response from backend:', text);

      return Response.json(
        { error: 'Invalid response from server', details: text },
        { status: response.status || 500 }
      );
    }
  } catch (error) {
    return Response.json(
      { error: 'Failed to login' },
      { status: 500 }
    );
  }
}