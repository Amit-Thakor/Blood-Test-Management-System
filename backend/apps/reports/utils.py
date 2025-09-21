"""
Utility classes for report generation and delivery.
"""
import os
import uuid
from datetime import datetime
from django.conf import settings
from django.template.loader import render_to_string
from django.core.mail import EmailMessage
from django.utils import timezone
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
import weasyprint
import io

from .models import GeneratedReport, ReportDelivery, ReportAnalytics


class ReportGenerator:
    """
    Utility class for generating reports in various formats.
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom styles for reports."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            textColor=colors.HexColor('#2563EB')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.HexColor('#1F2937')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        ))
    
    def generate_report(self, report, include_charts=False, watermark=''):
        """
        Generate a report file based on the report object.
        """
        try:
            start_time = timezone.now()
            
            # Update status to generating
            report.status = GeneratedReport.ReportStatus.GENERATING
            report.save()
            
            # Generate content based on format
            if report.format == GeneratedReport.ReportFormat.PDF:
                success = self._generate_pdf_report(report, include_charts, watermark)
            elif report.format == GeneratedReport.ReportFormat.HTML:
                success = self._generate_html_report(report, include_charts)
            elif report.format == GeneratedReport.ReportFormat.DOCX:
                success = self._generate_docx_report(report, include_charts)
            else:
                success = False
                report.error_message = "Unsupported report format"
            
            # Update report status and timing
            end_time = timezone.now()
            report.generation_time = end_time - start_time
            
            if success:
                report.status = GeneratedReport.ReportStatus.COMPLETED
                # Get file size
                if report.file_path and os.path.exists(report.file_path.path):
                    report.file_size = os.path.getsize(report.file_path.path)
            else:
                report.status = GeneratedReport.ReportStatus.FAILED
                if not report.error_message:
                    report.error_message = "Unknown error during report generation"
            
            report.save()
            
            # Create analytics record
            ReportAnalytics.objects.get_or_create(report=report)
            
            return success
            
        except Exception as e:
            report.status = GeneratedReport.ReportStatus.FAILED
            report.error_message = str(e)
            report.save()
            return False
    
    def _generate_pdf_report(self, report, include_charts=False, watermark=''):
        """Generate PDF report using ReportLab."""
        try:
            # Create file path
            filename = f"{report.report_id}.pdf"
            file_path = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            story = []
            
            # Add title
            title = Paragraph(report.title, self.styles['CustomTitle'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # Add patient information
            patient = report.booking.patient
            patient_info = [
                ['Patient Name:', patient.get_full_name()],
                ['Patient ID:', patient.id],
                ['Date of Birth:', patient.date_of_birth.strftime('%B %d, %Y') if patient.date_of_birth else 'N/A'],
                ['Gender:', patient.get_gender_display() if patient.gender else 'N/A'],
                ['Phone:', patient.phone_number or 'N/A'],
                ['Email:', patient.email],
            ]
            
            patient_table = Table(patient_info, colWidths=[2*inch, 3*inch])
            patient_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F3F4F6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(Paragraph('Patient Information', self.styles['CustomHeading']))
            story.append(patient_table)
            story.append(Spacer(1, 20))
            
            # Add test results
            story.append(Paragraph('Test Results', self.styles['CustomHeading']))
            
            results_data = [['Test Name', 'Result', 'Reference Range', 'Status']]
            
            for result in report.booking.results.all():
                status_color = colors.green if result.status == 'normal' else colors.red
                results_data.append([
                    result.test.name,
                    f"{result.value} {result.unit}" if result.value else result.text_result,
                    result.reference_range or f"{result.test.normal_range_min}-{result.test.normal_range_max} {result.test.unit}",
                    result.get_status_display()
                ])
            
            results_table = Table(results_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1*inch])
            results_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')])
            ]))
            
            story.append(results_table)
            story.append(Spacer(1, 20))
            
            # Add booking information
            booking_info = [
                ['Booking ID:', report.booking.booking_id],
                ['Booking Date:', report.booking.created_at.strftime('%B %d, %Y')],
                ['Test Date:', report.booking.scheduled_date.strftime('%B %d, %Y') if report.booking.scheduled_date else 'N/A'],
                ['Report Date:', report.created_at.strftime('%B %d, %Y')],
            ]
            
            booking_table = Table(booking_info, colWidths=[2*inch, 3*inch])
            booking_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F3F4F6')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(Paragraph('Booking Information', self.styles['CustomHeading']))
            story.append(booking_table)
            
            # Add watermark if provided
            if watermark:
                story.append(Spacer(1, 20))
                watermark_para = Paragraph(f"<i>{watermark}</i>", self.styles['CustomNormal'])
                story.append(watermark_para)
            
            # Build PDF
            doc.build(story)
            
            # Save file path to report
            report.file_path = f'reports/{filename}'
            return True
            
        except Exception as e:
            report.error_message = f"PDF generation failed: {str(e)}"
            return False
    
    def _generate_html_report(self, report, include_charts=False):
        """Generate HTML report."""
        try:
            # Generate HTML content
            html_content = self.generate_html_preview(report.booking, report.template)
            
            # Save HTML content
            report.html_content = html_content
            
            # Create file path
            filename = f"{report.report_id}.html"
            file_path = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Write HTML file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Save file path to report
            report.file_path = f'reports/{filename}'
            return True
            
        except Exception as e:
            report.error_message = f"HTML generation failed: {str(e)}"
            return False
    
    def _generate_docx_report(self, report, include_charts=False):
        """Generate DOCX report (placeholder implementation)."""
        try:
            # This would require python-docx library
            # For now, we'll generate HTML and convert
            html_content = self.generate_html_preview(report.booking, report.template)
            
            # Create file path
            filename = f"{report.report_id}.html"  # Temporary HTML file
            file_path = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Write HTML file (would convert to DOCX in real implementation)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Save file path to report
            report.file_path = f'reports/{filename}'
            return True
            
        except Exception as e:
            report.error_message = f"DOCX generation failed: {str(e)}"
            return False
    
    def generate_html_preview(self, booking, template=None):
        """Generate HTML preview of a report."""
        context = {
            'booking': booking,
            'patient': booking.patient,
            'results': booking.results.all(),
            'template': template,
            'generated_at': timezone.now(),
        }
        
        # Use template if provided, otherwise use default
        template_name = 'reports/default_report.html'
        if template and template.report_type:
            template_name = f'reports/{template.report_type}_report.html'
        
        try:
            return render_to_string(template_name, context)
        except:
            # Fallback to basic HTML if template not found
            return self._generate_basic_html(context)
    
    def _generate_basic_html(self, context):
        """Generate basic HTML report as fallback."""
        booking = context['booking']
        patient = context['patient']
        results = context['results']
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Blood Test Report - {booking.booking_id}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .section {{ margin-bottom: 20px; }}
                .section h2 {{ color: #2563EB; border-bottom: 2px solid #2563EB; padding-bottom: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .abnormal {{ color: red; font-weight: bold; }}
                .normal {{ color: green; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Blood Test Report</h1>
                <p>Report ID: {booking.booking_id}</p>
                <p>Generated on: {context['generated_at'].strftime('%B %d, %Y at %I:%M %p')}</p>
            </div>
            
            <div class="section">
                <h2>Patient Information</h2>
                <table>
                    <tr><td><strong>Name:</strong></td><td>{patient.get_full_name()}</td></tr>
                    <tr><td><strong>Email:</strong></td><td>{patient.email}</td></tr>
                    <tr><td><strong>Phone:</strong></td><td>{patient.phone_number or 'N/A'}</td></tr>
                    <tr><td><strong>Date of Birth:</strong></td><td>{patient.date_of_birth.strftime('%B %d, %Y') if patient.date_of_birth else 'N/A'}</td></tr>
                    <tr><td><strong>Gender:</strong></td><td>{patient.get_gender_display() if patient.gender else 'N/A'}</td></tr>
                </table>
            </div>
            
            <div class="section">
                <h2>Test Results</h2>
                <table>
                    <thead>
                        <tr>
                            <th>Test Name</th>
                            <th>Result</th>
                            <th>Reference Range</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody>
        """
        
        for result in results:
            status_class = 'normal' if result.status == 'normal' else 'abnormal'
            result_value = f"{result.value} {result.unit}" if result.value else result.text_result
            reference_range = result.reference_range or f"{result.test.normal_range_min}-{result.test.normal_range_max} {result.test.unit}"
            
            html += f"""
                        <tr>
                            <td>{result.test.name}</td>
                            <td>{result_value}</td>
                            <td>{reference_range}</td>
                            <td class="{status_class}">{result.get_status_display()}</td>
                        </tr>
            """
        
        html += """
                    </tbody>
                </table>
            </div>
            
            <div class="section">
                <h2>Booking Information</h2>
                <table>
        """
        
        html += f"""
                    <tr><td><strong>Booking ID:</strong></td><td>{booking.booking_id}</td></tr>
                    <tr><td><strong>Booking Date:</strong></td><td>{booking.created_at.strftime('%B %d, %Y')}</td></tr>
                    <tr><td><strong>Test Date:</strong></td><td>{booking.scheduled_date.strftime('%B %d, %Y') if booking.scheduled_date else 'N/A'}</td></tr>
                    <tr><td><strong>Total Amount:</strong></td><td>₹{booking.total_amount}</td></tr>
        """
        
        html += """
                </table>
            </div>
        </body>
        </html>
        """
        
        return html


class ReportDeliveryService:
    """
    Service class for delivering reports via various methods.
    """
    
    def deliver_report(self, delivery):
        """
        Deliver a report based on the delivery method.
        """
        try:
            delivery.status = ReportDelivery.DeliveryStatus.PENDING
            delivery.save()
            
            if delivery.method == ReportDelivery.DeliveryMethod.EMAIL:
                success = self._send_email(delivery)
            elif delivery.method == ReportDelivery.DeliveryMethod.SMS:
                success = self._send_sms(delivery)
            elif delivery.method == ReportDelivery.DeliveryMethod.WHATSAPP:
                success = self._send_whatsapp(delivery)
            else:
                success = False
                delivery.error_message = "Unsupported delivery method"
            
            if success:
                delivery.status = ReportDelivery.DeliveryStatus.SENT
                delivery.sent_at = timezone.now()
            else:
                delivery.status = ReportDelivery.DeliveryStatus.FAILED
            
            delivery.save()
            return success
            
        except Exception as e:
            delivery.status = ReportDelivery.DeliveryStatus.FAILED
            delivery.error_message = str(e)
            delivery.save()
            return False
    
    def _send_email(self, delivery):
        """Send report via email."""
        try:
            report = delivery.report
            
            subject = f"Blood Test Report - {report.booking.booking_id}"
            message = delivery.message or f"""
            Dear {report.booking.patient.get_full_name()},
            
            Your blood test report is ready. Please find the attached report.
            
            Booking ID: {report.booking.booking_id}
            Report ID: {report.report_id}
            
            Thank you for choosing our services.
            
            Best regards,
            Blood Test Management System
            """
            
            email = EmailMessage(
                subject=subject,
                body=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[delivery.recipient]
            )
            
            # Attach report file if available
            if report.file_path and os.path.exists(report.file_path.path):
                email.attach_file(report.file_path.path)
            
            email.send()
            
            # Update report email status
            report.email_sent = True
            report.email_sent_at = timezone.now()
            report.save()
            
            return True
            
        except Exception as e:
            delivery.error_message = f"Email delivery failed: {str(e)}"
            return False
    
    def _send_sms(self, delivery):
        """Send report notification via SMS (placeholder)."""
        try:
            # This would integrate with SMS service like Twilio
            # For now, just mark as sent
            delivery.external_id = f"sms_{uuid.uuid4().hex[:8]}"
            return True
            
        except Exception as e:
            delivery.error_message = f"SMS delivery failed: {str(e)}"
            return False
    
    def _send_whatsapp(self, delivery):
        """Send report notification via WhatsApp (placeholder)."""
        try:
            # This would integrate with WhatsApp Business API
            # For now, just mark as sent
            delivery.external_id = f"wa_{uuid.uuid4().hex[:8]}"
            return True
            
        except Exception as e:
            delivery.error_message = f"WhatsApp delivery failed: {str(e)}"
            return False
