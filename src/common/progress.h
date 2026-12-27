#pragma once
#include "common.h"

extern bool g_bZSignProgressEnabled;

class ZProgress
{
public:
	static void SetEnabled(bool enabled) { g_bZSignProgressEnabled = enabled; }

	static void StageStart(const char* stage, size_t total, const string& path = "")
	{
		Emit("stage", stage, "started", 0, total, path, "");
	}

	static void Update(const char* stage, size_t current, size_t total,
					   const string& path = "", const string& message = "")
	{
		Emit("progress", stage, "update", current, total, path, message);
	}

	static void StageComplete(const char* stage, size_t current, size_t total,
							  bool success, const string& path = "")
	{
		Emit("stage", stage, success ? "complete" : "failed",
			 success ? total : current, total, path, "");
	}

private:
	static string Escape(const string& value)
	{
		string escaped;
		for (size_t i = 0; i < value.size(); ++i) {
			unsigned char ch = (unsigned char)value[i];
			switch (ch) {
			case '"': escaped += "\\\""; break;
			case '\\': escaped += "\\\\"; break;
			case '\b': escaped += "\\b"; break;
			case '\f': escaped += "\\f"; break;
			case '\n': escaped += "\\n"; break;
			case '\r': escaped += "\\r"; break;
			case '\t': escaped += "\\t"; break;
			default:
				if (ch < 0x20) {
					char buffer[7];
					snprintf(buffer, sizeof(buffer), "\\u%04x", (unsigned int)ch);
					escaped += buffer;
				} else {
					escaped += (char)ch;
				}
				break;
			}
		}
		return escaped;
	}

	static void Emit(const char* type, const char* stage, const char* status,
					 size_t current, size_t total, const string& path,
					 const string& message)
	{
		if (!g_bZSignProgressEnabled) return;
		size_t percent = total == 0 ? 0 : (current * 100) / total;
		if (0 == strcmp(status, "complete")) percent = 100;

		string escapedPath = Escape(path);
		string escapedMessage = Escape(message);
		printf("{\"type\":\"%s\",\"stage\":\"%s\",\"status\":\"%s\","
			   "\"current\":%zu,\"total\":%zu,\"percent\":%zu,"
			   "\"path\":\"%s\",\"message\":\"%s\"}\n",
			   type, stage, status, current, total, percent,
			   escapedPath.c_str(), escapedMessage.c_str());
		fflush(stdout);
	}
};
