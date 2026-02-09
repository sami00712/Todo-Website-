// frontend/src/app/api/auth/register/route.ts
import { NextRequest } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { email, password, confirm_password } = body;

    // Register the user with all required fields
    const registerResponse = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password, confirm_password }),
    });

    // Check if the response is JSON before parsing
    const registerContentType = registerResponse.headers.get('content-type');
    let registerData;
    if (registerContentType && registerContentType.includes('application/json')) {
      registerData = await registerResponse.json();
    } else {
      // If response is not JSON, return an error
      const text = await registerResponse.text();
      console.error('Non-JSON response from backend on register:', text);

      return Response.json(
        { error: 'Invalid response from server during registration', details: text },
        { status: registerResponse.status || 500 }
      );
    }

    // Return the response from registration (which includes token and user data)
    return Response.json(registerData, {
      status: registerResponse.status,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  } catch (error) {
    console.error('Registration error:', error);
    return Response.json(
      { error: 'Failed to register' },
      { status: 500 }
    );
  }
}