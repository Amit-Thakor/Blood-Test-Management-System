'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  DocumentTextIcon, 
  EyeIcon,
  ArrowDownTrayIcon,
  CalendarIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { formatDate } from '@/lib/utils';

// Mock data for demonstration
const reports = [
  {
    id: 1,
    title: 'Complete Blood Count (CBC)',
    date: '2024-01-15',
    status: 'completed',
    type: 'Blood Test',
    doctor: 'Dr. Smith',
    results: {
      hemoglobin: { value: 14.2, unit: 'g/dL', normal: '12.0-15.5', status: 'normal' },
      wbc: { value: 7500, unit: '/μL', normal: '4000-11000', status: 'normal' },
      platelets: { value: 250000, unit: '/μL', normal: '150000-450000', status: 'normal' },
      rbc: { value: 4.8, unit: 'million/μL', normal: '4.2-5.4', status: 'normal' }
    }
  },
  {
    id: 2,
    title: 'Lipid Profile',
    date: '2024-01-10',
    status: 'completed',
    type: 'Blood Test',
    doctor: 'Dr. Johnson',
    results: {
      totalCholesterol: { value: 220, unit: 'mg/dL', normal: '<200', status: 'high' },
      hdl: { value: 45, unit: 'mg/dL', normal: '>40', status: 'normal' },
      ldl: { value: 140, unit: 'mg/dL', normal: '<100', status: 'high' },
      triglycerides: { value: 180, unit: 'mg/dL', normal: '<150', status: 'high' }
    }
  },
  {
    id: 3,
    title: 'Thyroid Function Test',
    date: '2024-01-05',
    status: 'completed',
    type: 'Blood Test',
    doctor: 'Dr. Wilson',
    results: {
      tsh: { value: 2.5, unit: 'mIU/L', normal: '0.4-4.0', status: 'normal' },
      t3: { value: 1.2, unit: 'ng/mL', normal: '0.8-2.0', status: 'normal' },
      t4: { value: 8.5, unit: 'μg/dL', normal: '5.0-12.0', status: 'normal' }
    }
  },
  {
    id: 4,
    title: 'Diabetes Panel',
    date: '2023-12-28',
    status: 'processing',
    type: 'Blood Test',
    doctor: 'Dr. Brown',
    results: null
  }
];

const getStatusColor = (status: string) => {
  switch (status) {
    case 'completed':
      return 'success';
    case 'processing':
      return 'warning';
    case 'pending':
      return 'secondary';
    default:
      return 'secondary';
  }
};

const getResultStatus = (status: string) => {
  switch (status) {
    case 'normal':
      return { color: 'text-green-600', icon: CheckCircleIcon, bg: 'bg-green-100' };
    case 'high':
    case 'low':
      return { color: 'text-red-600', icon: ExclamationTriangleIcon, bg: 'bg-red-100' };
    default:
      return { color: 'text-gray-600', icon: CheckCircleIcon, bg: 'bg-gray-100' };
  }
};

export default function ReportsPage() {
  const [selectedReport, setSelectedReport] = useState<typeof reports[0] | null>(null);

  const handleViewReport = (report: typeof reports[0]) => {
    setSelectedReport(report);
  };

  const handleDownloadReport = (reportId: number) => {
    // Mock download
    alert(`Downloading report ${reportId}...`);
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">My Reports</h1>
        <p className="text-gray-600 mt-2">View and download your test reports</p>
      </div>

      <div className="grid lg:grid-cols-3 gap-8">
        {/* Reports List */}
        <div className="lg:col-span-2">
          <Card>
            <CardHeader>
              <CardTitle>Recent Reports</CardTitle>
            </CardHeader>
            <CardBody>
              <div className="space-y-4">
                {reports.map((report, index) => (
                  <motion.div
                    key={report.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.1 }}
                    className="p-4 border border-gray-200 rounded-lg hover:border-gray-300 transition-colors"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <DocumentTextIcon className="h-5 w-5 text-gray-400" />
                          <h3 className="font-semibold text-gray-900">{report.title}</h3>
                          <Badge variant={getStatusColor(report.status)}>
                            {report.status}
                          </Badge>
                        </div>
                        <div className="space-y-1 text-sm text-gray-600">
                          <div className="flex items-center space-x-4">
                            <div className="flex items-center">
                              <CalendarIcon className="h-4 w-4 mr-1" />
                              {formatDate(report.date)}
                            </div>
                            <div className="flex items-center">
                              <ClockIcon className="h-4 w-4 mr-1" />
                              {report.type}
                            </div>
                          </div>
                          <div>Doctor: {report.doctor}</div>
                        </div>
                      </div>
                      <div className="flex space-x-2 ml-4">
                        {report.status === 'completed' && (
                          <>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleViewReport(report)}
                            >
                              <EyeIcon className="h-4 w-4 mr-1" />
                              View
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              onClick={() => handleDownloadReport(report.id)}
                            >
                              <ArrowDownTrayIcon className="h-4 w-4 mr-1" />
                              Download
                            </Button>
                          </>
                        )}
                        {report.status === 'processing' && (
                          <Badge variant="warning">Processing</Badge>
                        )}
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </CardBody>
          </Card>
        </div>

        {/* Report Details */}
        <div>
          <Card className="sticky top-24">
            <CardHeader>
              <CardTitle>Report Details</CardTitle>
            </CardHeader>
            <CardBody>
              {!selectedReport ? (
                <div className="text-center py-8">
                  <DocumentTextIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500">Select a report to view details</p>
                </div>
              ) : (
                <div className="space-y-6">
                  <div>
                    <h3 className="font-semibold text-gray-900 mb-2">{selectedReport.title}</h3>
                    <div className="space-y-1 text-sm text-gray-600">
                      <div>Date: {formatDate(selectedReport.date)}</div>
                      <div>Doctor: {selectedReport.doctor}</div>
                      <div>Type: {selectedReport.type}</div>
                    </div>
                  </div>

                  {selectedReport.results ? (
                    <div>
                      <h4 className="font-medium text-gray-900 mb-3">Test Results</h4>
                      <div className="space-y-3">
                        {Object.entries(selectedReport.results).map(([key, result]) => {
                          const statusInfo = getResultStatus(result.status);
                          const StatusIcon = statusInfo.icon;
                          
                          return (
                            <div key={key} className="p-3 bg-gray-50 rounded-lg">
                              <div className="flex items-center justify-between mb-1">
                                <span className="font-medium text-gray-900 capitalize">
                                  {key.replace(/([A-Z])/g, ' $1').trim()}
                                </span>
                                <div className={`flex items-center ${statusInfo.color}`}>
                                  <StatusIcon className="h-4 w-4 mr-1" />
                                  <span className="text-xs font-medium uppercase">
                                    {result.status}
                                  </span>
                                </div>
                              </div>
                              <div className="flex justify-between text-sm">
                                <span>
                                  <strong>{result.value}</strong> {result.unit}
                                </span>
                                <span className="text-gray-500">
                                  Normal: {result.normal}
                                </span>
                              </div>
                            </div>
                          );
                        })}
                      </div>

                      <div className="pt-4 border-t">
                        <Button
                          onClick={() => handleDownloadReport(selectedReport.id)}
                          fullWidth
                        >
                          <ArrowDownTrayIcon className="h-4 w-4 mr-2" />
                          Download Full Report
                        </Button>
                      </div>
                    </div>
                  ) : (
                    <div className="text-center py-4">
                      <Badge variant="warning">Results Pending</Badge>
                      <p className="text-sm text-gray-500 mt-2">
                        Your test is being processed. Results will be available soon.
                      </p>
                    </div>
                  )}
                </div>
              )}
            </CardBody>
          </Card>
        </div>
      </div>
    </div>
  );
}
