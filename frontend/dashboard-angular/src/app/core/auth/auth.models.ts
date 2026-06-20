export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'operator' | 'manager';
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  full_name: string;
  password: string;
  role: 'operator' | 'manager';
}
