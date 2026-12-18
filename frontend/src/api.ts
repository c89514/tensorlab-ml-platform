const TOKEN_KEY = 'tensorlab_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null) {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }
  if (token) {
    headers.set('Authorization', `Bearer ${token}`);
  }

  const resp = await fetch(`/api${path}`, {
    ...options,
    headers,
  });

  if (!resp.ok) {
    let message = `Lỗi HTTP ${resp.status}`;
    try {
      const err = await resp.json();
      if (err?.detail) {
        message = typeof err.detail === 'string' ? err.detail : JSON.stringify(err.detail);
      }
    } catch {
      // ignore json parse failure
    }
    throw new Error(message);
  }
  return resp.json() as Promise<T>;
}

export const LEVEL_LABELS: Record<string, string> = {
  beginner: 'Cơ bản',
  intermediate: 'Trung cấp',
  advanced: 'Nâng cao',
};

export const DOMAIN_LABELS: Record<string, string> = {
  linear_algebra: 'Toán học & Xác suất',
  preprocessing: 'Tiền xử lý & Chuỗi thời gian',
  optimization: 'Tối ưu hóa & Hàm mất mát',
  supervised_ml: 'Học máy Có giám sát',
  unsupervised_ml: 'Học không giám sát',
  evaluation: 'Đánh giá & MLOps',
  nlp_cv: 'NLP, CV & Hệ gợi ý',
  deep_learning: 'Deep Learning & Kiến trúc',
};

export const TASK_TYPE_LABELS: Record<string, string> = {
  regression: 'Hồi quy',
  classification: 'Phân loại',
  clustering: 'Phân cụm',
};
