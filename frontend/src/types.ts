export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'student' | 'instructor' | 'admin';
  xp: number;
  streak_days: number;
  onboarding_completed?: boolean;
  placement_level?: string;
  created_at?: string;
}

export interface CourseSummary {
  id: number;
  slug: string;
  title: string;
  description: string;
  level: 'beginner' | 'intermediate' | 'advanced';
  category: string;
  skill_domain: string;
  thumbnail_color: string;
  estimated_hours: number;
  lesson_minutes?: number;
  total_minutes?: number;
  order_index: number;
  total_lessons: number;
  completed_lessons: number;
  total_problems: number;
  solved_problems: number;
  enrolled?: boolean;
  progress_pct: number;
}

export interface LessonItem {
  id: number;
  slug: string;
  title: string;
  content_md: string;
  code_example: string;
  video_url?: string;
  video_title?: string;
  duration_minutes: number;
  order_index: number;
  skill_domain: string;
  completed: boolean;
}

export interface QuizQuestion {
  id: string;
  question: string;
  options: string[];
  correct_index?: number;
  explanation?: string;
}

export interface QuizItem {
  id: number;
  title: string;
  skill_domain: string;
  questions: QuizQuestion[];
  last_attempt: {
    score: number;
    correct_count: number;
    total_count: number;
  } | null;
}

export interface CourseDetail {
  id: number;
  slug: string;
  title: string;
  description: string;
  level: 'beginner' | 'intermediate' | 'advanced';
  category: string;
  skill_domain: string;
  thumbnail_color: string;
  estimated_hours: number;
  lesson_minutes?: number;
  total_minutes?: number;
  enrolled?: boolean;
  lessons: LessonItem[];
  problems: {
    id: number;
    slug: string;
    title: string;
    difficulty: string;
    category: string;
    skill_domain: string;
    lesson_id: number | null;
    xp_reward: number;
    best_score: number | null;
    solved: boolean;
  }[];
  quizzes: QuizItem[];
}

export interface ProblemSummary {
  id: number;
  slug: string;
  title: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  category: string;
  skill_domain: string;
  course_id: number | null;
  dataset_slug: string | null;
  dataset_name: string | null;
  xp_reward: number;
  best_score: number | null;
  attempts: number;
  solved: boolean;
}

export interface ProblemDetail {
  id: number;
  slug: string;
  title: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  category: string;
  skill_domain: string;
  course_id: number | null;
  course_slug: string | null;
  course_title: string | null;
  dataset: {
    slug: string;
    name: string;
    row_count: number;
    col_count: number;
    target_column: string;
  } | null;
  prerequisites: string[];
  description_md: string;
  starter_code: string;
  solution_code: string | null;
  hints: string[];
  public_tests: { name: string; code: string; weight: number }[];
  hidden_tests_count: number;
  total_tests_count: number;
  xp_reward: number;
  submissions: {
    id: number;
    status: string;
    score: number;
    passed_tests: number;
    total_tests: number;
    runtime_ms: number;
    code: string;
    created_at: string;
  }[];
}

export interface ExecutionResult {
  status: 'passed' | 'failed' | 'error' | 'timeout';
  score: number;
  passed_tests: number;
  total_tests: number;
  runtime_ms: number;
  stdout: string;
  stderr: string;
  test_results: {
    name: string;
    passed: boolean;
    is_hidden: boolean;
    weight: number;
    message: string;
  }[];
  metrics: Record<string, unknown>;
  plots: string[];
  submission_id?: number | null;
  xp_earned: number;
}

export interface DatasetSummary {
  id: number;
  slug: string;
  name: string;
  description: string;
  filename: string;
  task_type: string;
  row_count: number;
  col_count: number;
  target_column: string;
  source_note: string;
}

export interface DatasetDetail extends DatasetSummary {
  columns: {
    name: string;
    dtype: string;
    is_numeric: boolean;
    missing: number;
    unique: number;
    mean?: number;
    std?: number;
    min?: number;
    max?: number;
  }[];
  preview: Record<string, unknown>[];
  histograms: Record<string, { bin: string; count: number }[]>;
}

export interface SkillMastery {
  domain: string;
  label: string;
  mastery: number;
  solved_problems: number;
  total_problems: number;
  completed_lessons: number;
  total_lessons: number;
}

export interface Recommendation {
  type: string;
  priority: number;
  badge: string;
  title: string;
  domain: string;
  domain_label: string;
  difficulty: string;
  reason: string;
  action_url: string;
  action_label: string;
}

export interface DashboardData {
  user: User;
  placement_assessment?: {
    determined_level: string;
    score_pct: number;
    recommended_courses: {
      id: number;
      slug: string;
      title: string;
      level: string;
      enrolled: boolean;
    }[];
  } | null;
  kpis: {
    xp: number;
    streak_days: number;
    solved_problems: number;
    total_problems: number;
    completed_lessons: number;
    total_lessons: number;
    total_submissions: number;
    avg_score: number;
    quiz_attempts: number;
    overall_level: string;
  };
  skill_mastery: SkillMastery[];
  recommendations: Recommendation[];
  score_trend: {
    index: number;
    problem: string;
    score: number;
    status: string;
    date: string;
  }[];
  course_progress: {
    slug: string;
    title: string;
    level: string;
    completed_lessons: number;
    total_lessons: number;
    progress_pct: number;
  }[];
  recent_submissions: {
    id: number;
    problem_slug: string;
    problem_title: string;
    status: string;
    score: number;
    passed_tests: number;
    total_tests: number;
    runtime_ms: number;
    created_at: string;
  }[];
}
