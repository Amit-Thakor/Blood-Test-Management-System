'use client';

import { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import {
  BeakerIcon,
  ClockIcon,
  ShieldCheckIcon,
  UserGroupIcon,
  ChartBarIcon,
  DocumentTextIcon,
  PhoneIcon,
  EnvelopeIcon,
  MapPinIcon,
  CheckCircleIcon,
  ArrowRightIcon,
  PlayCircleIcon,
} from '@heroicons/react/24/outline';
import { Button } from '@/components/ui/Button';
import { Card, CardBody } from '@/components/ui/Card';

const features = [
  {
    name: 'Easy Test Booking',
    description: 'Book blood tests online with just a few clicks. Choose from home collection or lab visit.',
    icon: BeakerIcon,
    color: 'text-blue-600',
    bgColor: 'bg-blue-100',
  },
  {
    name: 'Quick Results',
    description: 'Get your test results within 24-48 hours with instant notifications.',
    icon: ClockIcon,
    color: 'text-green-600',
    bgColor: 'bg-green-100',
  },
  {
    name: 'Secure & Private',
    description: 'Your health data is encrypted and stored securely with complete privacy.',
    icon: ShieldCheckIcon,
    color: 'text-purple-600',
    bgColor: 'bg-purple-100',
  },
  {
    name: 'Expert Staff',
    description: 'Certified lab technicians and doctors ensure accurate results.',
    icon: UserGroupIcon,
    color: 'text-orange-600',
    bgColor: 'bg-orange-100',
  },
  {
    name: 'Digital Reports',
    description: 'Download PDF reports and track your health trends over time.',
    icon: DocumentTextIcon,
    color: 'text-pink-600',
    bgColor: 'bg-pink-100',
  },
  {
    name: 'Health Analytics',
    description: 'Visualize your health data with interactive charts and insights.',
    icon: ChartBarIcon,
    color: 'text-indigo-600',
    bgColor: 'bg-indigo-100',
  },
];

const testimonials = [
  {
    name: 'Sarah Johnson',
    role: 'Patient',
    image: '/avatars/sarah.jpg',
    content: 'The home collection service is amazing! Professional staff and quick results.',
  },
  {
    name: 'Dr. Michael Chen',
    role: 'Healthcare Provider',
    image: '/avatars/michael.jpg',
    content: 'Excellent platform for managing patient test results. Very user-friendly.',
  },
  {
    name: 'Priya Sharma',
    role: 'Patient',
    image: '/avatars/priya.jpg',
    content: 'Love the digital reports and health tracking features. Highly recommended!',
  },
];

const stats = [
  { label: 'Happy Patients', value: '10,000+' },
  { label: 'Tests Completed', value: '50,000+' },
  { label: 'Lab Locations', value: '25+' },
  { label: 'Success Rate', value: '99.9%' },
];

export function LandingPage() {
  const [isVideoPlaying, setIsVideoPlaying] = useState(false);

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="bg-white shadow-sm border-b border-gray-200">
        <div className="container">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-2">
              <BeakerIcon className="h-8 w-8 text-primary-600" />
              <span className="text-xl font-bold text-gray-900">BloodTest Pro</span>
            </div>
            
            <div className="hidden md:flex items-center space-x-8">
              <Link href="#features" className="text-gray-600 hover:text-primary-600 transition-colors">
                Features
              </Link>
              <Link href="#about" className="text-gray-600 hover:text-primary-600 transition-colors">
                About
              </Link>
              <Link href="#contact" className="text-gray-600 hover:text-primary-600 transition-colors">
                Contact
              </Link>
            </div>
            
            <div className="flex items-center space-x-4">
              <Link href="/auth/login">
                <Button variant="ghost">Sign In</Button>
              </Link>
              <Link href="/auth/register">
                <Button>Get Started</Button>
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-50 to-accent-50 py-20 lg:py-32">
        <div className="container">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
            >
              <h1 className="text-4xl lg:text-6xl font-bold text-gray-900 leading-tight">
                Modern Blood Test
                <span className="text-gradient"> Management</span>
              </h1>
              <p className="text-xl text-gray-600 mt-6 leading-relaxed">
                Book blood tests online, get results fast, and manage your health with our 
                comprehensive digital platform. Professional, secure, and convenient.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 mt-8">
                <Link href="/auth/register">
                  <Button size="lg" rightIcon={<ArrowRightIcon />}>
                    Book Your Test
                  </Button>
                </Link>
                <Button
                  variant="ghost"
                  size="lg"
                  leftIcon={<PlayCircleIcon />}
                  onClick={() => setIsVideoPlaying(true)}
                >
                  Watch Demo
                </Button>
              </div>
              
              <div className="flex items-center space-x-6 mt-8">
                {stats.map((stat, index) => (
                  <div key={index} className="text-center">
                    <div className="text-2xl font-bold text-primary-600">{stat.value}</div>
                    <div className="text-sm text-gray-600">{stat.label}</div>
                  </div>
                ))}
              </div>
            </motion.div>
            
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="relative"
            >
              <div className="relative bg-white rounded-2xl shadow-large p-8">
                <div className="absolute -top-4 -right-4 bg-primary-600 text-white px-4 py-2 rounded-full text-sm font-medium">
                  ✨ New Platform
                </div>
                
                <div className="space-y-6">
                  <div className="flex items-center space-x-4">
                    <div className="bg-primary-100 p-3 rounded-full">
                      <BeakerIcon className="h-6 w-6 text-primary-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">Quick Booking</h3>
                      <p className="text-gray-600 text-sm">Book tests in under 2 minutes</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-4">
                    <div className="bg-success-100 p-3 rounded-full">
                      <ClockIcon className="h-6 w-6 text-success-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">Fast Results</h3>
                      <p className="text-gray-600 text-sm">Get results within 24 hours</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-4">
                    <div className="bg-purple-100 p-3 rounded-full">
                      <ShieldCheckIcon className="h-6 w-6 text-purple-600" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">100% Secure</h3>
                      <p className="text-gray-600 text-sm">Your data is always protected</p>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="section">
        <div className="container">
          <div className="text-center mb-16">
            <h2 className="text-3xl lg:text-4xl font-bold text-gray-900">
              Why Choose Our Platform?
            </h2>
            <p className="text-xl text-gray-600 mt-4 max-w-3xl mx-auto">
              Experience the future of healthcare with our comprehensive blood test management system
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={feature.name}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
              >
                <Card hover className="h-full">
                  <CardBody>
                    <div className={`inline-flex p-3 rounded-lg ${feature.bgColor} mb-4`}>
                      <feature.icon className={`h-6 w-6 ${feature.color}`} />
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {feature.name}
                    </h3>
                    <p className="text-gray-600">
                      {feature.description}
                    </p>
                  </CardBody>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="section bg-gray-50">
        <div className="container">
          <div className="text-center mb-16">
            <h2 className="text-3xl lg:text-4xl font-bold text-gray-900">
              How It Works
            </h2>
            <p className="text-xl text-gray-600 mt-4">
              Get your blood test done in 3 simple steps
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                step: '1',
                title: 'Book Online',
                description: 'Choose your tests and preferred time slot',
                icon: '📅',
              },
              {
                step: '2',
                title: 'Sample Collection',
                description: 'Our certified staff collects your sample',
                icon: '🩸',
              },
              {
                step: '3',
                title: 'Get Results',
                description: 'Receive digital reports with insights',
                icon: '📊',
              },
            ].map((step, index) => (
              <motion.div
                key={step.step}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.2 }}
                viewport={{ once: true }}
                className="text-center"
              >
                <div className="relative">
                  <div className="bg-primary-600 text-white w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                    {step.step}
                  </div>
                  <div className="text-4xl mb-4">{step.icon}</div>
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {step.title}
                </h3>
                <p className="text-gray-600">
                  {step.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials Section */}
      <section className="section">
        <div className="container">
          <div className="text-center mb-16">
            <h2 className="text-3xl lg:text-4xl font-bold text-gray-900">
              What Our Users Say
            </h2>
            <p className="text-xl text-gray-600 mt-4">
              Trusted by thousands of patients and healthcare providers
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            {testimonials.map((testimonial, index) => (
              <motion.div
                key={testimonial.name}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5, delay: index * 0.1 }}
                viewport={{ once: true }}
              >
                <Card>
                  <CardBody>
                    <div className="flex items-center mb-4">
                      <div className="bg-gray-200 w-12 h-12 rounded-full flex items-center justify-center">
                        <span className="text-lg font-semibold text-gray-600">
                          {testimonial.name.charAt(0)}
                        </span>
                      </div>
                      <div className="ml-4">
                        <h4 className="font-semibold text-gray-900">{testimonial.name}</h4>
                        <p className="text-sm text-gray-600">{testimonial.role}</p>
                      </div>
                    </div>
                    <p className="text-gray-600 italic">"{testimonial.content}"</p>
                    <div className="flex text-yellow-400 mt-4">
                      {[...Array(5)].map((_, i) => (
                        <span key={i}>⭐</span>
                      ))}
                    </div>
                  </CardBody>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="section bg-primary-600">
        <div className="container text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2 className="text-3xl lg:text-4xl font-bold text-white mb-4">
              Ready to Get Started?
            </h2>
            <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
              Join thousands of satisfied customers and experience the future of blood test management
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link href="/auth/register">
                <Button size="lg" variant="secondary">
                  Create Free Account
                </Button>
              </Link>
              <Link href="/auth/login">
                <Button size="lg" variant="ghost" className="text-white border-white hover:bg-white hover:text-primary-600">
                  Sign In
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <BeakerIcon className="h-8 w-8 text-primary-400" />
                <span className="text-xl font-bold">BloodTest Pro</span>
              </div>
              <p className="text-gray-400">
                Modern blood test management platform for better healthcare.
              </p>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Services</h3>
              <ul className="space-y-2 text-gray-400">
                <li>Blood Tests</li>
                <li>Home Collection</li>
                <li>Digital Reports</li>
                <li>Health Analytics</li>
              </ul>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Company</h3>
              <ul className="space-y-2 text-gray-400">
                <li>About Us</li>
                <li>Careers</li>
                <li>Privacy Policy</li>
                <li>Terms of Service</li>
              </ul>
            </div>
            
            <div>
              <h3 className="font-semibold mb-4">Contact</h3>
              <div className="space-y-2 text-gray-400">
                <div className="flex items-center space-x-2">
                  <PhoneIcon className="h-4 w-4" />
                  <span>+91 98765 43210</span>
                </div>
                <div className="flex items-center space-x-2">
                  <EnvelopeIcon className="h-4 w-4" />
                  <span>support@bloodtestpro.com</span>
                </div>
                <div className="flex items-center space-x-2">
                  <MapPinIcon className="h-4 w-4" />
                  <span>Mumbai, India</span>
                </div>
              </div>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400">
            <p>&copy; 2024 BloodTest Pro. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
