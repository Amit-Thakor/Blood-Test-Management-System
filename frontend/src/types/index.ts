// User Types
export interface User {
  id: number;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  phone_number?: string;
  date_of_birth?: string;
  gender?: 'male' | 'female' | 'other';
  role: 'patient' | 'admin' | 'lab_staff' | 'doctor';
  address_line_1?: string;
  address_line_2?: string;
  city?: string;
  state?: string;
  postal_code?: string;
  country?: string;
  profile_picture?: string;
  emergency_contact_name?: string;
  emergency_contact_phone?: string;
  emergency_contact_relationship?: string;
  is_verified: boolean;
  is_active: boolean;
  age?: number;
  created_at: string;
  updated_at: string;
}

export interface UserProfile extends User {
  blood_group?: string;
  allergies?: string;
  medical_conditions?: string;
  medications?: string;
  employee_id?: string;
  department?: string;
  specialization?: string;
  license_number?: string;
  preferred_language?: string;
}

// Authentication Types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  password: string;
  password_confirm: string;
  phone_number?: string;
  date_of_birth?: string;
  gender?: string;
  role?: string;
}

export interface AuthTokens {
  access: string;
  refresh: string;
}

export interface AuthResponse {
  message: string;
  user: User;
  tokens: AuthTokens;
}

// Test Types
export interface TestCategory {
  id: number;
  name: string;
  description: string;
  icon: string;
  color: string;
  is_active: boolean;
  test_count: number;
  created_at: string;
  updated_at: string;
}

export interface BloodTest {
  id: number;
  name: string;
  code: string;
  category: number;
  category_name: string;
  category_color: string;
  description: string;
  preparation_instructions: string;
  price: string;
  duration_hours: number;
  fasting_required: boolean;
  sample_type: 'blood' | 'urine' | 'stool' | 'saliva' | 'other';
  normal_range_min?: string;
  normal_range_max?: string;
  unit: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface TestPackage {
  id: number;
  name: string;
  code: string;
  description: string;
  tests: BloodTest[];
  original_price: string;
  discounted_price: string;
  discount_percentage: string;
  savings: string;
  is_popular: boolean;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

// Booking Types
export interface TestBooking {
  id: number;
  booking_id: string;
  patient: number;
  patient_name: string;
  patient_email: string;
  booking_type: 'home_collection' | 'lab_visit';
  status: 'pending' | 'confirmed' | 'sample_collected' | 'in_progress' | 'completed' | 'cancelled';
  preferred_date: string;
  preferred_time_slot: 'morning' | 'afternoon' | 'evening';
  scheduled_date?: string;
  scheduled_time?: string;
  collection_address?: string;
  subtotal: string;
  discount_amount: string;
  tax_amount: string;
  total_amount: string;
  assigned_staff?: number;
  assigned_staff_name?: string;
  patient_notes?: string;
  staff_notes?: string;
  booking_items: TestBookingItem[];
  packages: TestPackage[];
  created_at: string;
  updated_at: string;
}

export interface TestBookingItem {
  id: number;
  test: number;
  test_name: string;
  test_code: string;
  price: string;
}

export interface CreateBookingData {
  booking_type: 'home_collection' | 'lab_visit';
  preferred_date: string;
  preferred_time_slot: 'morning' | 'afternoon' | 'evening';
  collection_address?: string;
  patient_notes?: string;
  test_ids?: number[];
  package_ids?: number[];
}

// Payment Types
export interface PaymentMethod {
  id: number;
  name: string;
  method_type: 'credit_card' | 'debit_card' | 'upi' | 'net_banking' | 'wallet' | 'cash' | 'bank_transfer';
  description: string;
  is_active: boolean;
  is_online: boolean;
  processing_fee_percentage: string;
  processing_fee_fixed: string;
  gateway_name: string;
  icon: string;
  display_order: number;
}

export interface Payment {
  id: number;
  payment_id: string;
  booking: number;
  booking_id: string;
  payment_method: number;
  payment_method_name: string;
  payment_type: 'booking' | 'refund' | 'partial_payment' | 'additional_charge';
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled' | 'refunded' | 'partially_refunded';
  amount: string;
  processing_fee: string;
  total_amount: string;
  currency: string;
  gateway_transaction_id?: string;
  customer_name: string;
  customer_email: string;
  customer_phone: string;
  payment_date?: string;
  failure_reason?: string;
  notes?: string;
  refund_amount: string;
  refund_date?: string;
  refund_reason?: string;
  created_at: string;
  updated_at: string;
}

export interface Discount {
  id: number;
  code: string;
  name: string;
  description: string;
  discount_type: 'percentage' | 'fixed_amount' | 'free_test';
  percentage_value?: string;
  fixed_amount?: string;
  applicable_on: 'all_tests' | 'specific_tests' | 'packages' | 'minimum_order';
  minimum_order_value?: string;
  maximum_discount?: string;
  usage_limit?: number;
  usage_limit_per_user?: number;
  used_count: number;
  valid_from: string;
  valid_until: string;
  is_active: boolean;
  is_public: boolean;
  is_currently_valid: boolean;
  created_at: string;
  updated_at: string;
}

// Report Types
export interface TestResult {
  id: number;
  booking: number;
  test: number;
  test_name: string;
  test_code: string;
  test_unit: string;
  value?: string;
  text_result?: string;
  status: 'normal' | 'abnormal' | 'critical' | 'pending';
  reference_range: string;
  normal_range: string;
  unit: string;
  comments?: string;
  processed_by?: number;
  processed_by_name?: string;
  verified_by?: number;
  verified_by_name?: string;
  verified_at?: string;
  created_at: string;
  updated_at: string;
}

export interface GeneratedReport {
  id: number;
  report_id: string;
  booking: number;
  booking_id: string;
  patient_name: string;
  template?: number;
  template_name?: string;
  title: string;
  format: 'pdf' | 'html' | 'docx';
  status: 'generating' | 'completed' | 'failed' | 'sent';
  file_path?: string;
  file_url?: string;
  file_size?: number;
  generated_by?: number;
  generated_by_name?: string;
  generation_time?: string;
  error_message?: string;
  email_sent: boolean;
  email_sent_at?: string;
  download_count: number;
  last_downloaded_at?: string;
  created_at: string;
  updated_at: string;
}

// Notification Types
export interface Notification {
  id: number;
  recipient: number;
  recipient_name: string;
  template?: number;
  template_name?: string;
  notification_type: string;
  channel: 'email' | 'sms' | 'push' | 'in_app' | 'whatsapp';
  subject: string;
  message: string;
  html_content?: string;
  status: 'pending' | 'sent' | 'delivered' | 'read' | 'failed' | 'cancelled';
  priority: 'low' | 'normal' | 'high' | 'urgent';
  recipient_address: string;
  scheduled_at?: string;
  sent_at?: string;
  delivered_at?: string;
  read_at?: string;
  error_message?: string;
  retry_count: number;
  max_retries: number;
  external_id?: string;
  metadata: Record<string, any>;
  related_object_info?: {
    type: string;
    id: string;
    description: string;
  };
  created_at: string;
  updated_at: string;
}

export interface NotificationPreference {
  email_enabled: boolean;
  sms_enabled: boolean;
  push_enabled: boolean;
  whatsapp_enabled: boolean;
  booking_notifications: boolean;
  payment_notifications: boolean;
  result_notifications: boolean;
  reminder_notifications: boolean;
  marketing_notifications: boolean;
  quiet_hours_start?: string;
  quiet_hours_end?: string;
  timezone: string;
  updated_at: string;
}

// API Response Types
export interface ApiResponse<T = any> {
  message?: string;
  data?: T;
  error?: string;
  errors?: Record<string, string[]>;
  tokens?: AuthTokens;
  user?: User;
}

export interface PaginatedResponse<T = any> {
  count: number;
  next?: string;
  previous?: string;
  results: T[];
}

// Statistics Types
export interface DashboardStats {
  total_bookings: number;
  pending_bookings: number;
  completed_bookings: number;
  cancelled_bookings: number;
  total_revenue: string;
  monthly_bookings: Array<{
    month: string;
    count: number;
  }>;
  popular_tests: Array<{
    name: string;
    booking_count: number;
  }>;
}

export interface PaymentStats {
  total_payments: number;
  completed_payments: number;
  failed_payments: number;
  pending_payments: number;
  total_revenue: string;
  total_refunds: string;
  payments_by_method: Record<string, number>;
  monthly_revenue: Array<{
    month: string;
    revenue: string;
  }>;
  average_transaction_value: string;
}

// Form Types
export interface FormField {
  name: string;
  label: string;
  type: 'text' | 'email' | 'password' | 'number' | 'date' | 'select' | 'textarea' | 'checkbox' | 'radio';
  placeholder?: string;
  required?: boolean;
  options?: Array<{ value: string; label: string }>;
  validation?: Record<string, any>;
}

// UI Types
export interface MenuItem {
  name: string;
  href: string;
  icon?: React.ComponentType<any>;
  current?: boolean;
  badge?: string | number;
  children?: MenuItem[];
}

export interface TabItem {
  id: string;
  name: string;
  icon?: React.ComponentType<any>;
  current?: boolean;
  count?: number;
}

export interface TableColumn<T = any> {
  key: keyof T | string;
  label: string;
  sortable?: boolean;
  render?: (value: any, row: T) => React.ReactNode;
  className?: string;
}

export interface FilterOption {
  key: string;
  label: string;
  type: 'select' | 'date' | 'text' | 'number';
  options?: Array<{ value: string; label: string }>;
  placeholder?: string;
}

// Chart Types
export interface ChartData {
  labels: string[];
  datasets: Array<{
    label: string;
    data: number[];
    backgroundColor?: string | string[];
    borderColor?: string | string[];
    borderWidth?: number;
  }>;
}

// Error Types
export interface ApiError {
  message: string;
  status?: number;
  code?: string;
  details?: Record<string, any>;
}

// File Types
export interface FileUpload {
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'completed' | 'error';
  error?: string;
  url?: string;
}
