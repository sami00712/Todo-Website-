// frontend/src/app/api/auth/logout/route.ts
import { NextRequest } from 'next/server';

export async function POST(request: NextRequest) {
  try {
    // Currently, logout just clears the token from the frontend
    // No backend call needed since we're using JWT tokens

    return Response.json(
      { success: true, message: 'Logged out successfully' },
      { status: 200 }
    );
  } catch (error) {
    return Response.json(
      { error: 'Failed to logout' },
      { status: 500 }
    );
  }
}