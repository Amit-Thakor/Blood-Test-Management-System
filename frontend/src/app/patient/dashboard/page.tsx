'use client';

import { motion } from 'framer-motion';
import {
  BeakerIcon,
  CalendarIcon,
  DocumentTextIcon,
  CreditCardIcon,
  BellIcon,
  ChartBarIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline';
import { useAuth } from '@/hooks/useAuth';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import Link from 'next/link';

export default function PatientDashboard() {
  const { user } = useAuth();

  // Mock data for demonstration
  const stats = {
    totalTests: 12,
    completedTests: 8,
    pendingTests: 3,
    totalReports: 8
  };

  const recentBookings = [
    {
      id: 1,
      booking_id: 'BK001',
      status: 'completed',
      date: '2024-01-15',
      amount: 1500,
      testName: 'Complete Blood Count'
    },
    {
      id: 2,
      booking_id: 'BK002',
      status: 'pending',
      date: '2024-01-20',
      amount: 800,
      testName: 'Diabetes Panel'
    },
    {
      id: 3,
      booking_id: 'BK003',
      status: 'confirmed',
      date: '2024-01-18',
      amount: 1200,
      testName: 'Thyroid Function'
    }
  ];

  const recentReports = [
    {
      id: 1,
      title: 'Complete Blood Count (CBC)',
      status: 'completed',
      date: '2024-01-15',
      type: 'Blood Test'
    },
    {
      id: 2,
      title: 'Lipid Profile',
      status: 'completed',
      date: '2024-01-10',
      type: 'Blood Test'
    },
    {
      id: 3,
      title: 'Thyroid Function Test',
      status: 'processing',
      date: '2024-01-08',
      type: 'Blood Test'
    }
  ];

  const notifications = [
    {
      id: 1,
      subject: 'Test Results Available',
      message: 'Your CBC results are now available for download.',
      status: 'unread',
      date: '2024-01-15'
    },
    {
      id: 2,
      subject: 'Appointment Reminder',
      message: 'Your home collection is scheduled for tomorrow.',
      status: 'unread',
      date: '2024-01-14'
    },
    {
      id: 3,
      subject: 'Payment Successful',
      message: 'Payment for booking BK001 completed successfully.',
      status: 'read',
      date: '2024-01-13'
    }
  ];

  const quickActions = [
    {
      name: 'Book New Test',
      description: 'Schedule your blood test',
      icon: BeakerIcon,
      href: '/patient/book-test',
      color: 'bg-primary-500',
    },
    {
      name: 'View Reports',
      description: 'Access your test results',
      icon: DocumentTextIcon,
      href: '/patient/reports',
      color: 'bg-green-500',
    },
    {
      name: 'Payment History',
      description: 'View your transactions',
      icon: CreditCardIcon,
      href: '/patient/payments',
      color: 'bg-blue-500',
    },
    {
      name: 'Notifications',
      description: 'Check your updates',
      icon: BellIcon,
      href: '/patient/notifications',
      color: 'bg-purple-500',
    },
  ];

  const getStatusColor = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
        return 'success';
      case 'confirmed':
      case 'in_progress':
        return 'primary';
      case 'pending':
        return 'warning';
      case 'cancelled':
        return 'error';
      default:
        return 'secondary';
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
    }).format(amount);
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">
                Welcome back, {user?.first_name || 'Patient'}!
              </h1>
              <p className="text-gray-600 mt-1">
                Here's what's happening with your health journey
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <Link href="/patient/notifications">
                <Button variant="ghost" className="relative">
                  <BellIcon className="h-5 w-5" />
                  <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                    2
                  </span>
                </Button>
              </Link>
              <Link href="/patient/book-test">
                <Button>Book New Test</Button>
              </Link>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Quick Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardBody>
              <div className="flex items-center">
                <div className="bg-primary-100 p-3 rounded-full">
                  <BeakerIcon className="h-6 w-6 text-primary-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Total Tests</p>
                  <p className="text-2xl font-bold text-gray-900">{stats.totalTests}</p>
                </div>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardBody>
              <div className="flex items-center">
                <div className="bg-green-100 p-3 rounded-full">
                  <CheckCircleIcon className="h-6 w-6 text-green-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Completed</p>
                  <p className="text-2xl font-bold text-gray-900">{stats.completedTests}</p>
                </div>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardBody>
              <div className="flex items-center">
                <div className="bg-yellow-100 p-3 rounded-full">
                  <ClockIcon className="h-6 w-6 text-yellow-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Pending</p>
                  <p className="text-2xl font-bold text-gray-900">{stats.pendingTests}</p>
                </div>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardBody>
              <div className="flex items-center">
                <div className="bg-blue-100 p-3 rounded-full">
                  <DocumentTextIcon className="h-6 w-6 text-blue-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Reports</p>
                  <p className="text-2xl font-bold text-gray-900">{stats.totalReports}</p>
                </div>
              </div>
            </CardBody>
          </Card>
        </div>

        {/* Quick Actions */}
        <div className="mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {quickActions.map((action, index) => (
              <motion.div
                key={action.name}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
              >
                <Link href={action.href}>
                  <Card className="h-full cursor-pointer hover:shadow-lg transition-shadow">
                    <CardBody>
                      <div className="flex items-center">
                        <div className={`p-3 rounded-full ${action.color}`}>
                          <action.icon className="h-6 w-6 text-white" />
                        </div>
                        <div className="ml-4">
                          <h3 className="font-medium text-gray-900">{action.name}</h3>
                          <p className="text-sm text-gray-600">{action.description}</p>
                        </div>
                      </div>
                    </CardBody>
                  </Card>
                </Link>
              </motion.div>
            ))}
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          {/* Recent Bookings */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Recent Bookings</CardTitle>
                <Link href="/patient/book-test">
                  <Button variant="ghost" size="sm">View All</Button>
                </Link>
              </div>
            </CardHeader>
            <CardBody>
              <div className="space-y-4">
                {recentBookings.map((booking) => (
                  <div key={booking.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <h4 className="font-medium text-gray-900">
                          {booking.testName}
                        </h4>
                        <Badge variant={getStatusColor(booking.status)}>
                          {booking.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">
                        {formatDate(booking.date)} • {formatCurrency(booking.amount)}
                      </p>
                    </div>
                    <Button variant="ghost" size="sm">View</Button>
                  </div>
                ))}
              </div>
            </CardBody>
          </Card>

          {/* Recent Reports */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Recent Reports</CardTitle>
                <Link href="/patient/reports">
                  <Button variant="ghost" size="sm">View All</Button>
                </Link>
              </div>
            </CardHeader>
            <CardBody>
              <div className="space-y-4">
                {recentReports.map((report) => (
                  <div key={report.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <h4 className="font-medium text-gray-900">
                          {report.title}
                        </h4>
                        <Badge variant={report.status === 'completed' ? 'success' : 'warning'}>
                          {report.status}
                        </Badge>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">
                        {formatDate(report.date)} • {report.type}
                      </p>
                    </div>
                    <div className="flex items-center space-x-2">
                      {report.status === 'completed' && (
                        <Button variant="ghost" size="sm">
                          Download
                        </Button>
                      )}
                      <Button variant="ghost" size="sm">View</Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardBody>
          </Card>
        </div>

        {/* Recent Notifications */}
        <Card className="mt-8">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Recent Notifications</CardTitle>
              <Link href="/patient/notifications">
                <Button variant="ghost" size="sm">View All</Button>
              </Link>
            </div>
          </CardHeader>
          <CardBody>
            <div className="space-y-4">
              {notifications.slice(0, 3).map((notification) => (
                <div key={notification.id} className="flex items-start space-x-4 p-4 bg-gray-50 rounded-lg">
                  <div className={`p-2 rounded-full ${notification.status === 'read' ? 'bg-gray-200' : 'bg-primary-100'}`}>
                    <BellIcon className={`h-4 w-4 ${notification.status === 'read' ? 'text-gray-500' : 'text-primary-600'}`} />
                  </div>
                  <div className="flex-1">
                    <h4 className={`font-medium ${notification.status === 'read' ? 'text-gray-700' : 'text-gray-900'}`}>
                      {notification.subject}
                    </h4>
                    <p className="text-sm text-gray-600 mt-1">
                      {notification.message}
                    </p>
                    <p className="text-xs text-gray-500 mt-2">
                      {formatDate(notification.date)}
                    </p>
                  </div>
                  {notification.status !== 'read' && (
                    <div className="w-2 h-2 bg-primary-600 rounded-full mt-2"></div>
                  )}
                </div>
              ))}
            </div>
          </CardBody>
        </Card>
      </div>
    </div>
  );
}
