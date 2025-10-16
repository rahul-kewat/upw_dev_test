<?php

namespace App\Http\Middleware;

use Closure;
use Firebase\JWT\JWT;
use Firebase\JWT\Key;
use App\Models\User;

class JwtMiddleware
{
    public function handle($request, Closure $next)
    {
        $auth = $request->bearerToken();
        if (! $auth) {
            return response()->json(['success' => false, 'error' => ['code' => 'AUTH_REQUIRED', 'message' => 'Authentication required']], 401);
        }

        try {
            $payload = JWT::decode($auth, new Key(env('JWT_SECRET', 'change-me'), 'HS256'));
            $user = User::find($payload->sub ?? null);
            if (! $user) {
                return response()->json(['success' => false, 'error' => ['code' => 'AUTH_REQUIRED', 'message' => 'Invalid token user']], 401);
            }
            // attach user
            $request->setUserResolver(function () use ($user) { return $user; });

        } catch (\Exception $e) {
            return response()->json(['success' => false, 'error' => ['code' => 'AUTH_REQUIRED', 'message' => 'Invalid token']], 401);
        }

        return $next($request);
    }
}
