import jsPDF from 'jspdf';
import 'jspdf-autotable';
import { format } from 'date-fns';

export const generatePDFReport = (alerts) => {
    const doc = new jsPDF();

    // Title
    doc.setFontSize(20);
    doc.setTextColor(40, 44, 52);
    doc.text("Mini SOC - Security Incident Report", 14, 22);

    // Metadata
    doc.setFontSize(11);
    doc.setTextColor(100);
    doc.text(`Generated: ${format(new Date(), 'yyyy-MM-dd HH:mm:ss')}`, 14, 30);
    doc.text(`Total Alerts: ${alerts.length}`, 14, 36);

    // Table
    const tableColumn = ["ID", "Time", "Severity", "Rule", "Status", "Source IP"];
    const tableRows = [];

    alerts.forEach(alert => {
        const alertData = [
            alert.id.substring(0, 8) + '...',
            format(new Date(alert.timestamp), 'HH:mm:ss'),
            alert.severity,
            alert.rule_name,
            alert.status,
            alert.source_ip || 'N/A'
        ];
        tableRows.push(alertData);
    });

    doc.autoTable(tableColumn, tableRows, { startY: 45 });

    // Footer
    doc.text("CONFIDENTIAL - INTERNAL USE ONLY", 14, doc.internal.pageSize.height - 10);

    doc.save(`soc_report_${format(new Date(), 'yyyyMMdd_HHmm')}.pdf`);
};
