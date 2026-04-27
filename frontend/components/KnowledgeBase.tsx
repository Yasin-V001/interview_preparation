'use client';

import { useState } from 'react';
import { ingestWikipedia, ingestPDF, queryKnowledgeBase } from '@/lib/api';
import { KnowledgeQueryResponse } from '@/types/interview';

export default function KnowledgeBase() {
  const [sessionId, setSessionId] = useState('');
  const [companyName, setCompanyName] = useState('');
  const [wikiPages, setWikiPages] = useState('');
  const [pdfFiles, setPdfFiles] = useState<File[]>([]);
  const [query, setQuery] = useState('');
  const [queryResult, setQueryResult] = useState<KnowledgeQueryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const showMessage = (type: 'success' | 'error', text: string) => {
    setMessage({ type, text });
    setTimeout(() => setMessage(null), 5000);
  };

  const handleWikipediaIngest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sessionId.trim() || !wikiPages.trim()) {
      showMessage('error', 'Session ID and Wikipedia pages are required');
      return;
    }

    setIsLoading(true);
    try {
      const pages = wikiPages.split(',').map(p => p.trim()).filter(p => p);
      await ingestWikipedia({
        session_id: sessionId,
        pages,
        company_name: companyName || undefined,
      });
      showMessage('success', `Successfully ingested ${pages.length} Wikipedia pages`);
      setWikiPages('');
    } catch (error) {
      showMessage('error', error instanceof Error ? error.message : 'Failed to ingest Wikipedia pages');
    }
    setIsLoading(false);
  };

  const handlePDFUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sessionId.trim() || pdfFiles.length === 0) {
      showMessage('error', 'Session ID and PDF files are required');
      return;
    }

    setIsLoading(true);
    try {
      await ingestPDF(sessionId, pdfFiles, companyName || undefined);
      showMessage('success', `Successfully ingested ${pdfFiles.length} PDF files`);
      setPdfFiles([]);
    } catch (error) {
      showMessage('error', error instanceof Error ? error.message : 'Failed to ingest PDF files');
    }
    setIsLoading(false);
  };

  const handleQuery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!sessionId.trim() || !query.trim()) {
      showMessage('error', 'Session ID and query are required');
      return;
    }

    setIsLoading(true);
    try {
      const result = await queryKnowledgeBase({
        session_id: sessionId,
        query,
        top_k: 5,
      });
      setQueryResult(result);
      showMessage('success', 'Query completed successfully');
    } catch (error) {
      showMessage('error', error instanceof Error ? error.message : 'Query failed');
    }
    setIsLoading(false);
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-8 mt-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Knowledge Base</h2>
      
      {message && (
        <div className={`mb-6 p-4 rounded-lg ${
          message.type === 'success' ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
        }`}>
          <p className={message.type === 'success' ? 'text-green-700' : 'text-red-700'}>{message.text}</p>
        </div>
      )}

      <div className="space-y-6">
        {/* Session ID and Company Name */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="sessionId" className="block text-sm font-medium text-gray-700 mb-2">
              Session ID *
            </label>
            <input
              id="sessionId"
              type="text"
              value={sessionId}
              onChange={(e) => setSessionId(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., demo-procore"
              disabled={isLoading}
            />
          </div>
          <div>
            <label htmlFor="companyName" className="block text-sm font-medium text-gray-700 mb-2">
              Company Name (Optional)
            </label>
            <input
              id="companyName"
              type="text"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              placeholder="e.g., Procore"
              disabled={isLoading}
            />
          </div>
        </div>

        {/* Wikipedia Ingestion */}
        <div className="border-t pt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Ingest Wikipedia Pages</h3>
          <form onSubmit={handleWikipediaIngest} className="space-y-4">
            <div>
              <label htmlFor="wikiPages" className="block text-sm font-medium text-gray-700 mb-2">
                Wikipedia Page Titles (comma-separated)
              </label>
              <input
                id="wikiPages"
                type="text"
                value={wikiPages}
                onChange={(e) => setWikiPages(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="e.g., Procore, Construction management software"
                disabled={isLoading}
              />
            </div>
            <button
              type="submit"
              disabled={isLoading}
              className="bg-indigo-600 text-white py-2 px-6 rounded-lg font-medium hover:bg-indigo-700 focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isLoading ? 'Ingesting...' : 'Ingest Wikipedia Pages'}
            </button>
          </form>
        </div>

        {/* PDF Upload */}
        <div className="border-t pt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Upload PDF Files</h3>
          <form onSubmit={handlePDFUpload} className="space-y-4">
            <div>
              <label htmlFor="pdfFiles" className="block text-sm font-medium text-gray-700 mb-2">
                Select PDF Files
              </label>
              <input
                id="pdfFiles"
                type="file"
                accept=".pdf"
                multiple
                onChange={(e) => setPdfFiles(Array.from(e.target.files || []))}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                disabled={isLoading}
              />
              {pdfFiles.length > 0 && (
                <p className="mt-2 text-sm text-gray-600">{pdfFiles.length} file(s) selected</p>
              )}
            </div>
            <button
              type="submit"
              disabled={isLoading}
              className="bg-indigo-600 text-white py-2 px-6 rounded-lg font-medium hover:bg-indigo-700 focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isLoading ? 'Uploading...' : 'Upload PDFs'}
            </button>
          </form>
        </div>

        {/* Query Knowledge Base */}
        <div className="border-t pt-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Query Knowledge Base</h3>
          <form onSubmit={handleQuery} className="space-y-4">
            <div>
              <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
                Your Question
              </label>
              <textarea
                id="query"
                rows={3}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                placeholder="e.g., What should I know before interviewing with Procore?"
                disabled={isLoading}
              />
            </div>
            <button
              type="submit"
              disabled={isLoading}
              className="bg-indigo-600 text-white py-2 px-6 rounded-lg font-medium hover:bg-indigo-700 focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isLoading ? 'Querying...' : 'Query Knowledge Base'}
            </button>
          </form>

          {queryResult && (
            <div className="mt-6 p-4 bg-gray-50 rounded-lg">
              <h4 className="font-semibold text-gray-900 mb-2">Answer:</h4>
              <p className="text-gray-700 mb-4">{queryResult.answer}</p>
              <h4 className="font-semibold text-gray-900 mb-2">Sources:</h4>
              <div className="space-y-3">
                {queryResult.sources.map((source, index) => (
                  <div key={index} className="p-3 bg-white rounded border border-gray-200">
                    <p className="text-sm text-gray-600 mb-1">
                      <span className="font-medium">Source:</span> {source.source}
                      <span className="ml-2 text-gray-400">Score: {source.score.toFixed(2)}</span>
                    </p>
                    <p className="text-sm text-gray-700">{source.text}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
