import apiClient from './apiClient';

export async function fetchMyCertificates() {
  const res = await apiClient.get('/certificates');
  return res.data?.data || [];
}

export async function issueCertificate(payload) {
  const res = await apiClient.post('/certificates/issue', payload);
  return res.data?.data;
}

export async function fetchCertificateDetail(certificateId) {
  const res = await apiClient.get(`/certificates/${certificateId}`);
  return res.data?.data;
}

export async function downloadCertificatePdf(certificateId) {
  const res = await apiClient.get(`/certificates/${certificateId}/download`, {
    responseType: 'blob',
  });
  const blob = new Blob([res.data], { type: 'application/pdf' });
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `${certificateId}.pdf`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
}

export async function verifyCertificatePublic(verificationCode) {
  const res = await apiClient.get(`/certificates/verify/${verificationCode}`);
  return res.data?.data;
}
