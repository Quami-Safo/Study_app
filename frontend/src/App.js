import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";
import { Upload, FileText, BookOpen, HelpCircle, CheckCircle, AlertCircle } from "lucide-react";
import { Button } from "./components/ui/button";
import { Card, CardHeader, CardTitle, CardContent } from "./components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Badge } from "./components/ui/badge";
import { Separator } from "./components/ui/separator";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [lectures, setLectures] = useState([]);
  const [dragActive, setDragActive] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      const allowedTypes = [
        'application/pdf',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation'
      ];
      
      if (allowedTypes.includes(selectedFile.type)) {
        setFile(selectedFile);
        setError(null);
      } else {
        setError("Please select a PDF or PowerPoint file");
        setFile(null);
      }
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const droppedFile = e.dataTransfer.files[0];
      const allowedTypes = [
        'application/pdf',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation'
      ];
      
      if (allowedTypes.includes(droppedFile.type)) {
        setFile(droppedFile);
        setError(null);
      } else {
        setError("Please select a PDF or PowerPoint file");
        setFile(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await axios.post(`${API}/upload-lecture`, formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setResult(response.data);
      loadLectures(); // Refresh the lecture list
    } catch (err) {
      console.error("Upload error:", err);
      setError(err.response?.data?.detail || "Error processing file. Please try again.");
    } finally {
      setUploading(false);
    }
  };

  const loadLectures = async () => {
    try {
      const response = await axios.get(`${API}/lectures`);
      setLectures(response.data);
    } catch (err) {
      console.error("Error loading lectures:", err);
    }
  };

  const resetUpload = () => {
    setFile(null);
    setResult(null);
    setError(null);
  };

  useEffect(() => {
    loadLectures();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-gray-200 sticky top-0 z-40">
        <div className="max-w-6xl mx-auto px-6 py-4">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg">
              <BookOpen className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-indigo-600 to-purple-600 bg-clip-text text-transparent">
                LectureAI
              </h1>
              <p className="text-sm text-gray-600">Transform your study materials into summaries and exam questions</p>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-8">
        <Tabs defaultValue="upload" className="space-y-6">
          <TabsList className="grid grid-cols-2 w-full max-w-md mx-auto">
            <TabsTrigger value="upload" className="flex items-center space-x-2">
              <Upload className="w-4 h-4" />
              <span>Upload</span>
            </TabsTrigger>
            <TabsTrigger value="history" className="flex items-center space-x-2">
              <FileText className="w-4 h-4" />
              <span>History</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="space-y-6">
            {!result ? (
              <Card className="bg-white/70 backdrop-blur-sm border-0 shadow-xl">
                <CardHeader className="text-center pb-4">
                  <CardTitle className="text-xl font-semibold text-gray-800">
                    Upload Your Lecture Material
                  </CardTitle>
                  <p className="text-gray-600 text-sm">
                    Support for PDF and PowerPoint files
                  </p>
                </CardHeader>
                <CardContent className="space-y-6">
                  {/* File Upload Area */}
                  <div
                    className={`border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 ${
                      dragActive
                        ? "border-indigo-500 bg-indigo-50"
                        : file
                        ? "border-green-500 bg-green-50"
                        : "border-gray-300 bg-gray-50 hover:border-indigo-400 hover:bg-indigo-50"
                    }`}
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                  >
                    {file ? (
                      <div className="space-y-3">
                        <CheckCircle className="w-12 h-12 text-green-500 mx-auto" />
                        <div>
                          <p className="font-medium text-green-700">{file.name}</p>
                          <p className="text-sm text-green-600">
                            {(file.size / 1024 / 1024).toFixed(2)} MB
                          </p>
                        </div>
                      </div>
                    ) : (
                      <div className="space-y-4">
                        <Upload className="w-12 h-12 text-gray-400 mx-auto" />
                        <div>
                          <p className="text-lg font-medium text-gray-700">
                            Drop your file here or click to browse
                          </p>
                          <p className="text-sm text-gray-500 mt-1">
                            PDF or PowerPoint files only
                          </p>
                        </div>
                      </div>
                    )}

                    <input
                      type="file"
                      onChange={handleFileChange}
                      accept=".pdf,.ppt,.pptx"
                      className="absolute inset-0 opacity-0 cursor-pointer"
                    />
                  </div>

                  {error && (
                    <div className="flex items-center space-x-2 p-3 bg-red-50 border border-red-200 rounded-lg">
                      <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
                      <p className="text-red-700 text-sm">{error}</p>
                    </div>
                  )}

                  {/* Upload Button */}
                  <div className="flex justify-center">
                    <Button
                      onClick={handleUpload}
                      disabled={!file || uploading}
                      className="bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-700 hover:to-purple-700 text-white px-8 py-2 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
                    >
                      {uploading ? (
                        <div className="flex items-center space-x-2">
                          <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                          <span>Processing...</span>
                        </div>
                      ) : (
                        "Generate Summary & Questions"
                      )}
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : (
              /* Results Display */
              <div className="space-y-6">
                <Card className="bg-white/70 backdrop-blur-sm border-0 shadow-xl">
                  <CardHeader className="pb-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        <CheckCircle className="w-6 h-6 text-green-500" />
                        <div>
                          <CardTitle className="text-lg font-semibold text-gray-800">
                            {result.filename}
                          </CardTitle>
                          <div className="flex items-center space-x-2 mt-1">
                            <Badge variant="outline" className="text-xs">
                              {result.file_type}
                            </Badge>
                            <span className="text-xs text-gray-500">
                              {new Date(result.timestamp).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      </div>
                      <Button
                        onClick={resetUpload}
                        variant="outline"
                        size="sm"
                        className="border-gray-300"
                      >
                        Upload Another
                      </Button>
                    </div>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <Tabs defaultValue="summary" className="w-full">
                      <TabsList className="grid grid-cols-2 w-full">
                        <TabsTrigger value="summary">Summary</TabsTrigger>
                        <TabsTrigger value="questions">Exam Questions</TabsTrigger>
                      </TabsList>
                      
                      <TabsContent value="summary" className="mt-4">
                        <div className="bg-blue-50 rounded-lg p-6">
                          <h3 className="font-semibold text-blue-900 mb-3 flex items-center">
                            <BookOpen className="w-5 h-5 mr-2" />
                            Lecture Summary
                          </h3>
                          <div className="prose prose-blue max-w-none">
                            <p className="text-blue-800 leading-relaxed whitespace-pre-wrap">
                              {result.summary}
                            </p>
                          </div>
                        </div>
                      </TabsContent>
                      
                      <TabsContent value="questions" className="mt-4">
                        <div className="bg-purple-50 rounded-lg p-6">
                          <h3 className="font-semibold text-purple-900 mb-4 flex items-center">
                            <HelpCircle className="w-5 h-5 mr-2" />
                            Exam Questions ({result.exam_questions?.length || 0})
                          </h3>
                          <div className="space-y-4">
                            {result.exam_questions?.map((question, index) => (
                              <div key={index} className="bg-white p-4 rounded-lg border border-purple-200">
                                <div className="flex">
                                  <span className="flex-shrink-0 w-6 h-6 bg-purple-100 text-purple-700 rounded-full text-sm font-medium flex items-center justify-center mr-3">
                                    {index + 1}
                                  </span>
                                  <p className="text-purple-800 leading-relaxed flex-1">
                                    {question}
                                  </p>
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      </TabsContent>
                    </Tabs>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>

          <TabsContent value="history" className="space-y-4">
            {lectures.length === 0 ? (
              <Card className="bg-white/70 backdrop-blur-sm border-0 shadow-xl">
                <CardContent className="text-center py-12">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-600">No lectures processed yet</p>
                  <p className="text-sm text-gray-500 mt-1">Upload your first lecture to get started</p>
                </CardContent>
              </Card>
            ) : (
              <div className="grid gap-4">
                {lectures.map((lecture) => (
                  <Card key={lecture.id} className="bg-white/70 backdrop-blur-sm border-0 shadow-lg hover:shadow-xl transition-all duration-200">
                    <CardHeader className="pb-3">
                      <div className="flex items-center justify-between">
                        <div className="flex items-center space-x-3">
                          <FileText className="w-5 h-5 text-indigo-500" />
                          <div>
                            <CardTitle className="text-base font-medium text-gray-800">
                              {lecture.filename}
                            </CardTitle>
                            <div className="flex items-center space-x-2 mt-1">
                              <Badge variant="outline" className="text-xs">
                                {lecture.file_type}
                              </Badge>
                              <span className="text-xs text-gray-500">
                                {new Date(lecture.timestamp).toLocaleDateString()}
                              </span>
                            </div>
                          </div>
                        </div>
                      </div>
                    </CardHeader>
                    <CardContent className="pt-0">
                      <div className="text-sm text-gray-600">
                        <div className="flex items-center space-x-4">
                          <span className="flex items-center">
                            <BookOpen className="w-4 h-4 mr-1" />
                            Summary available
                          </span>
                          <span className="flex items-center">
                            <HelpCircle className="w-4 h-4 mr-1" />
                            {lecture.exam_questions?.length || 0} questions
                          </span>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

export default App;