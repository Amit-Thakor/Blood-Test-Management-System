'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  CreditCardIcon, 
  CheckCircleIcon,
  XCircleIcon,
  ClockIcon,
  CalendarIcon,
  ReceiptRefundIcon
} from '@heroicons/react/24/outline';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { formatDate, formatCurrency } from '@/lib/utils';

// Mock data for demonstration
const payments = [
  {
    id: 1,
    paymentId: 'PAY001',
    bookingId: 'BK001',
    amount: 1500,
    status: 'completed',
    method: 'Credit Card',
    date: '2024-01-15',
    description: 'Complete Blood Count (CBC)',
    transactionId: 'TXN123456789'
  },
  {
    id: 2,
    paymentId: 'PAY002',
    bookingId: 'BK002',
    amount: 800,
    status: 'completed',
    method: 'UPI',
    date: '2024-01-10',
    description: 'Diabetes Panel',
    transactionId: 'TXN987654321'
  },
  {
    id: 3,
    paymentId: 'PAY003',
    bookingId: 'BK003',
    amount: 1200,
    status: 'pending',
    method: 'Net Banking',
    date: '2024-01-08',
    description: 'Thyroid Function Test',
    transactionId: 'TXN456789123'
  },
  {
    id: 4,
    paymentId: 'PAY004',
    bookingId: 'BK004',
    amount: 600,
    status: 'failed',
    method: 'Credit Card',
    date: '2024-01-05',
    description: 'Lipid Profile',
    transactionId: 'TXN789123456'
  }
];

const getStatusIcon = (status: string) => {
  switch (status) {
    case 'completed':
      return { icon: CheckCircleIcon, color: 'text-green-600', bg: 'bg-green-100' };
    case 'pending':
      return { icon: ClockIcon, color: 'text-yellow-600', bg: 'bg-yellow-100' };
    case 'failed':
      return { icon: XCircleIcon, color: 'text-red-600', bg: 'bg-red-100' };
    default:
      return { icon: ClockIcon, color: 'text-gray-600', bg: 'bg-gray-100' };
  }
};

const getStatusColor = (status: string) => {
  switch (status) {
    case 'completed':
      return 'success';
    case 'pending':
      return 'warning';
    case 'failed':
      return 'error';
    default:
      return 'secondary';
  }
};

export default function PaymentsPage() {
  const [selectedPayment, setSelectedPayment] = useState<typeof payments[0] | null>(null);
  const [filter, setFilter] = useState<'all' | 'completed' | 'pending' | 'failed'>('all');

  const filteredPayments = payments.filter(payment => 
    filter === 'all' || payment.status === filter
  );

  const totalPaid = payments
    .filter(p => p.status === 'completed')
    .reduce((sum, p) => sum + p.amount, 0);

  const pendingAmount = payments
    .filter(p => p.status === 'pending')
    .reduce((sum, p) => sum + p.amount, 0);

  const handleRetryPayment = (paymentId: string) => {
    alert(`Retrying payment ${paymentId}...`);
  };

  const handleDownloadReceipt = (paymentId: string) => {
    alert(`Downloading receipt for payment ${paymentId}...`);
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Payment History</h1>
        <p className="text-gray-600 mt-2">Track your payments and download receipts</p>
      </div>

      {/* Summary Cards */}
      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <Card>
          <CardBody>
            <div className="flex items-center">
              <div className="bg-green-100 p-3 rounded-full">
                <CheckCircleIcon className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Paid</p>
                <p className="text-2xl font-bold text-gray-900">{formatCurrency(totalPaid)}</p>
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
                <p className="text-2xl font-bold text-gray-900">{formatCurrency(pendingAmount)}</p>
              </div>
            </div>
          </CardBody>
        </Card>

        <Card>
          <CardBody>
            <div className="flex items-center">
              <div className="bg-blue-100 p-3 rounded-full">
                <CreditCardIcon className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Transactions</p>
                <p className="text-2xl font-bold text-gray-900">{payments.length}</p>
              </div>
            </div>
          </CardBody>
        </Card>
      </div>

      <div className="grid lg:grid-cols-3 gap-8">
        {/* Payments List */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Payment History</CardTitle>
                <div className="flex space-x-2">
                  {['all', 'completed', 'pending', 'failed'].map((status) => (
                    <Button
                      key={status}
                      variant={filter === status ? 'primary' : 'ghost'}
                      size="sm"
                      onClick={() => setFilter(status as any)}
                    >
                      {status.charAt(0).toUpperCase() + status.slice(1)}
                    </Button>
                  ))}
                </div>
              </div>
            </CardHeader>
            <CardBody>
              <div className="space-y-4">
                {filteredPayments.map((payment, index) => {
                  const statusInfo = getStatusIcon(payment.status);
                  const StatusIcon = statusInfo.icon;

                  return (
                    <motion.div
                      key={payment.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ duration: 0.3, delay: index * 0.1 }}
                      className="p-4 border border-gray-200 rounded-lg hover:border-gray-300 transition-colors cursor-pointer"
                      onClick={() => setSelectedPayment(payment)}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex items-start space-x-3">
                          <div className={`p-2 rounded-full ${statusInfo.bg}`}>
                            <StatusIcon className={`h-5 w-5 ${statusInfo.color}`} />
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center space-x-3 mb-1">
                              <h3 className="font-semibold text-gray-900">
                                {payment.paymentId}
                              </h3>
                              <Badge variant={getStatusColor(payment.status)}>
                                {payment.status}
                              </Badge>
                            </div>
                            <p className="text-sm text-gray-600 mb-2">{payment.description}</p>
                            <div className="flex items-center space-x-4 text-xs text-gray-500">
                              <div className="flex items-center">
                                <CalendarIcon className="h-3 w-3 mr-1" />
                                {formatDate(payment.date)}
                              </div>
                              <div>Method: {payment.method}</div>
                              <div>Booking: {payment.bookingId}</div>
                            </div>
                          </div>
                        </div>
                        <div className="text-right">
                          <div className="text-lg font-bold text-gray-900">
                            {formatCurrency(payment.amount)}
                          </div>
                          {payment.status === 'failed' && (
                            <Button
                              variant="error"
                              size="sm"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleRetryPayment(payment.paymentId);
                              }}
                              className="mt-2"
                            >
                              Retry
                            </Button>
                          )}
                        </div>
                      </div>
                    </motion.div>
                  );
                })}
              </div>
            </CardBody>
          </Card>
        </div>

        {/* Payment Details */}
        <div>
          <Card className="sticky top-24">
            <CardHeader>
              <CardTitle>Payment Details</CardTitle>
            </CardHeader>
            <CardBody>
              {!selectedPayment ? (
                <div className="text-center py-8">
                  <CreditCardIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500">Select a payment to view details</p>
                </div>
              ) : (
                <div className="space-y-6">
                  <div>
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="font-semibold text-gray-900">{selectedPayment.paymentId}</h3>
                      <Badge variant={getStatusColor(selectedPayment.status)}>
                        {selectedPayment.status}
                      </Badge>
                    </div>
                    
                    <div className="space-y-3 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Amount:</span>
                        <span className="font-semibold">{formatCurrency(selectedPayment.amount)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Date:</span>
                        <span>{formatDate(selectedPayment.date)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Method:</span>
                        <span>{selectedPayment.method}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Booking ID:</span>
                        <span>{selectedPayment.bookingId}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Transaction ID:</span>
                        <span className="font-mono text-xs">{selectedPayment.transactionId}</span>
                      </div>
                    </div>
                  </div>

                  <div className="border-t pt-4">
                    <h4 className="font-medium text-gray-900 mb-2">Description</h4>
                    <p className="text-sm text-gray-600">{selectedPayment.description}</p>
                  </div>

                  <div className="space-y-3">
                    {selectedPayment.status === 'completed' && (
                      <Button
                        onClick={() => handleDownloadReceipt(selectedPayment.paymentId)}
                        fullWidth
                        variant="secondary"
                      >
                        <ReceiptRefundIcon className="h-4 w-4 mr-2" />
                        Download Receipt
                      </Button>
                    )}
                    
                    {selectedPayment.status === 'failed' && (
                      <Button
                        onClick={() => handleRetryPayment(selectedPayment.paymentId)}
                        fullWidth
                        variant="primary"
                      >
                        Retry Payment
                      </Button>
                    )}

                    {selectedPayment.status === 'pending' && (
                      <div className="text-center py-4">
                        <ClockIcon className="h-8 w-8 text-yellow-500 mx-auto mb-2" />
                        <p className="text-sm text-gray-600">
                          Payment is being processed. This may take a few minutes.
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </CardBody>
          </Card>
        </div>
      </div>
    </div>
  );
}
