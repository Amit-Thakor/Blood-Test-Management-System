'use client';

import { useState } from 'react';
import { motion } from 'framer-motion';
import { 
  BeakerIcon, 
  CalendarIcon, 
  MapPinIcon,
  ClockIcon,
  CurrencyRupeeIcon
} from '@heroicons/react/24/outline';
import { Card, CardBody, CardHeader, CardTitle } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';

// Mock data for demonstration
const testCategories = [
  {
    id: 1,
    name: 'Basic Health Checkup',
    description: 'Complete blood count, blood sugar, cholesterol',
    price: 1500,
    duration: '2 hours',
    tests: ['CBC', 'Blood Sugar', 'Cholesterol', 'Liver Function']
  },
  {
    id: 2,
    name: 'Diabetes Panel',
    description: 'Comprehensive diabetes screening',
    price: 800,
    duration: '1 hour',
    tests: ['HbA1c', 'Fasting Glucose', 'Post Meal Glucose']
  },
  {
    id: 3,
    name: 'Thyroid Function',
    description: 'Complete thyroid hormone analysis',
    price: 1200,
    duration: '1.5 hours',
    tests: ['TSH', 'T3', 'T4', 'Anti-TPO']
  },
  {
    id: 4,
    name: 'Lipid Profile',
    description: 'Cholesterol and triglycerides analysis',
    price: 600,
    duration: '1 hour',
    tests: ['Total Cholesterol', 'HDL', 'LDL', 'Triglycerides']
  }
];

const timeSlots = [
  { id: 'morning', label: 'Morning (8:00 AM - 12:00 PM)', available: true },
  { id: 'afternoon', label: 'Afternoon (12:00 PM - 5:00 PM)', available: true },
  { id: 'evening', label: 'Evening (5:00 PM - 8:00 PM)', available: false }
];

export default function BookTestPage() {
  const [selectedTests, setSelectedTests] = useState<number[]>([]);
  const [bookingType, setBookingType] = useState<'home' | 'lab'>('home');
  const [selectedDate, setSelectedDate] = useState('');
  const [selectedTimeSlot, setSelectedTimeSlot] = useState('');
  const [address, setAddress] = useState('');

  const toggleTest = (testId: number) => {
    setSelectedTests(prev => 
      prev.includes(testId) 
        ? prev.filter(id => id !== testId)
        : [...prev, testId]
    );
  };

  const selectedTestsData = testCategories.filter(test => selectedTests.includes(test.id));
  const totalPrice = selectedTestsData.reduce((sum, test) => sum + test.price, 0);

  const handleBooking = () => {
    if (selectedTests.length === 0) {
      alert('Please select at least one test');
      return;
    }
    if (!selectedDate || !selectedTimeSlot) {
      alert('Please select date and time');
      return;
    }
    if (bookingType === 'home' && !address) {
      alert('Please enter your address for home collection');
      return;
    }

    // Mock booking success
    alert(`Booking confirmed! 
Tests: ${selectedTestsData.map(t => t.name).join(', ')}
Date: ${selectedDate}
Time: ${timeSlots.find(t => t.id === selectedTimeSlot)?.label}
Type: ${bookingType === 'home' ? 'Home Collection' : 'Lab Visit'}
Total: ₹${totalPrice}`);
  };

  return (
    <div className="max-w-6xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Book New Test</h1>
        <p className="text-gray-600 mt-2">Select tests and schedule your appointment</p>
      </div>

      <div className="grid lg:grid-cols-3 gap-8">
        {/* Test Selection */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Available Tests</CardTitle>
            </CardHeader>
            <CardBody>
              <div className="grid gap-4">
                {testCategories.map((test, index) => (
                  <motion.div
                    key={test.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.1 }}
                  >
                    <div 
                      className={`p-4 border rounded-lg cursor-pointer transition-all ${
                        selectedTests.includes(test.id) 
                          ? 'border-primary-500 bg-primary-50' 
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                      onClick={() => toggleTest(test.id)}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center space-x-3">
                            <input
                              type="checkbox"
                              checked={selectedTests.includes(test.id)}
                              onChange={() => toggleTest(test.id)}
                              className="h-4 w-4 text-primary-600 rounded border-gray-300"
                            />
                            <div>
                              <h3 className="font-semibold text-gray-900">{test.name}</h3>
                              <p className="text-sm text-gray-600 mt-1">{test.description}</p>
                            </div>
                          </div>
                          <div className="mt-3 flex flex-wrap gap-2">
                            {test.tests.map((testName) => (
                              <Badge key={testName} variant="secondary" size="sm">
                                {testName}
                              </Badge>
                            ))}
                          </div>
                        </div>
                        <div className="text-right ml-4">
                          <div className="text-lg font-bold text-primary-600">₹{test.price}</div>
                          <div className="text-sm text-gray-500 flex items-center">
                            <ClockIcon className="h-4 w-4 mr-1" />
                            {test.duration}
                          </div>
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </div>
            </CardBody>
          </Card>

          {/* Booking Details */}
          <Card>
            <CardHeader>
              <CardTitle>Booking Details</CardTitle>
            </CardHeader>
            <CardBody className="space-y-6">
              {/* Booking Type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  Collection Type
                </label>
                <div className="grid grid-cols-2 gap-4">
                  <div
                    className={`p-4 border rounded-lg cursor-pointer transition-all ${
                      bookingType === 'home' 
                        ? 'border-primary-500 bg-primary-50' 
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => setBookingType('home')}
                  >
                    <div className="flex items-center space-x-3">
                      <input
                        type="radio"
                        checked={bookingType === 'home'}
                        onChange={() => setBookingType('home')}
                        className="h-4 w-4 text-primary-600"
                      />
                      <div>
                        <div className="font-medium">Home Collection</div>
                        <div className="text-sm text-gray-500">Sample collected at your home</div>
                      </div>
                    </div>
                  </div>
                  <div
                    className={`p-4 border rounded-lg cursor-pointer transition-all ${
                      bookingType === 'lab' 
                        ? 'border-primary-500 bg-primary-50' 
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => setBookingType('lab')}
                  >
                    <div className="flex items-center space-x-3">
                      <input
                        type="radio"
                        checked={bookingType === 'lab'}
                        onChange={() => setBookingType('lab')}
                        className="h-4 w-4 text-primary-600"
                      />
                      <div>
                        <div className="font-medium">Lab Visit</div>
                        <div className="text-sm text-gray-500">Visit our lab center</div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Date Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Preferred Date
                </label>
                <input
                  type="date"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                  min={new Date().toISOString().split('T')[0]}
                  className="input"
                />
              </div>

              {/* Time Slot */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-3">
                  Time Slot
                </label>
                <div className="space-y-2">
                  {timeSlots.map((slot) => (
                    <div
                      key={slot.id}
                      className={`p-3 border rounded-lg cursor-pointer transition-all ${
                        !slot.available 
                          ? 'border-gray-200 bg-gray-50 cursor-not-allowed opacity-50'
                          : selectedTimeSlot === slot.id
                            ? 'border-primary-500 bg-primary-50'
                            : 'border-gray-200 hover:border-gray-300'
                      }`}
                      onClick={() => slot.available && setSelectedTimeSlot(slot.id)}
                    >
                      <div className="flex items-center space-x-3">
                        <input
                          type="radio"
                          checked={selectedTimeSlot === slot.id}
                          onChange={() => slot.available && setSelectedTimeSlot(slot.id)}
                          disabled={!slot.available}
                          className="h-4 w-4 text-primary-600"
                        />
                        <span className={slot.available ? 'text-gray-900' : 'text-gray-500'}>
                          {slot.label}
                        </span>
                        {!slot.available && (
                          <Badge variant="error" size="sm">Not Available</Badge>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Address for Home Collection */}
              {bookingType === 'home' && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Collection Address
                  </label>
                  <textarea
                    value={address}
                    onChange={(e) => setAddress(e.target.value)}
                    placeholder="Enter your complete address..."
                    rows={3}
                    className="input"
                  />
                </div>
              )}
            </CardBody>
          </Card>
        </div>

        {/* Booking Summary */}
        <div>
          <Card className="sticky top-24">
            <CardHeader>
              <CardTitle>Booking Summary</CardTitle>
            </CardHeader>
            <CardBody>
              {selectedTests.length === 0 ? (
                <p className="text-gray-500 text-center py-8">
                  No tests selected
                </p>
              ) : (
                <div className="space-y-4">
                  <div className="space-y-3">
                    {selectedTestsData.map((test) => (
                      <div key={test.id} className="flex justify-between items-start">
                        <div className="flex-1">
                          <div className="font-medium text-gray-900">{test.name}</div>
                          <div className="text-sm text-gray-500">{test.tests.length} tests</div>
                        </div>
                        <div className="font-semibold text-gray-900">₹{test.price}</div>
                      </div>
                    ))}
                  </div>
                  
                  <div className="border-t pt-4">
                    <div className="flex justify-between items-center">
                      <span className="text-lg font-semibold text-gray-900">Total</span>
                      <span className="text-xl font-bold text-primary-600">₹{totalPrice}</span>
                    </div>
                  </div>

                  {selectedDate && selectedTimeSlot && (
                    <div className="border-t pt-4 space-y-2">
                      <div className="flex items-center text-sm text-gray-600">
                        <CalendarIcon className="h-4 w-4 mr-2" />
                        {selectedDate}
                      </div>
                      <div className="flex items-center text-sm text-gray-600">
                        <ClockIcon className="h-4 w-4 mr-2" />
                        {timeSlots.find(t => t.id === selectedTimeSlot)?.label}
                      </div>
                      <div className="flex items-center text-sm text-gray-600">
                        <MapPinIcon className="h-4 w-4 mr-2" />
                        {bookingType === 'home' ? 'Home Collection' : 'Lab Visit'}
                      </div>
                    </div>
                  )}

                  <Button 
                    onClick={handleBooking}
                    fullWidth 
                    size="lg"
                    className="mt-6"
                  >
                    Book Now - ₹{totalPrice}
                  </Button>
                </div>
              )}
            </CardBody>
          </Card>
        </div>
      </div>
    </div>
  );
}
