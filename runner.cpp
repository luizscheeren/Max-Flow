#include <iostream>
#include <vector>
#include <queue>
#include <stack>
#include <chrono>
#include <fstream>
#include <sstream>
#include <string>
#include <iomanip>
#include <windows.h>
#include <psapi.h>
#include <intrin.h>

#ifndef EDGE_CPP
#define EDGE_CPP
    #include "edge.cpp"
#endif

#include "pushRelabel.cpp"
#include "dinic.cpp"
#include "edmondsKarp.cpp"
#include "fordFulkerson.cpp"

#pragma comment(lib, "psapi.lib")

using namespace std;

bool loadDimacsGraph(const string& filename, vector<vector<Edge>>& edges, int& s, int& t) {
    ifstream file(filename);
    if (!file.is_open()) return false;

    edges.clear();
    s = -1;
    t = -1;
    int numNodes = 0, numEdges = 0;
    char type;

    while (file >> type) {
        if (type == 'c') {
            string comment;
            getline(file, comment);
        } else if (type == 'p') {
            string problem_type;
            file >> problem_type >> numNodes >> numEdges;
            edges.resize(numNodes + 1);
        } else if (type == 'n') {
            int id;
            char role;
            file >> id >> role;
            if (role == 's') s = id;
            else if (role == 't') t = id;
        } else if (type == 'a') {
            int u, v, cap;
            file >> u >> v >> cap;
            add_edge(edges, u, v, cap);
        }
    }
    return true;
}

double getPeakRamMB(HANDLE hProcess) {
    PROCESS_MEMORY_COUNTERS_EX pmc;
    if (GetProcessMemoryInfo(hProcess, (PROCESS_MEMORY_COUNTERS*)&pmc, sizeof(pmc))) {
        return static_cast<double>(pmc.PeakWorkingSetSize) / (1024.0 * 1024.0);
    }
    return 0.0;
}

void printBoth(ostream& out, const string& msg) {
    out << msg;
    cout << msg;
}

void runSingleAlgorithm(const string& algo, const string& filename, const string& tempOutputFile) {
    vector<vector<Edge>> edges;
    int s = -1, t = -1;
    ofstream out(tempOutputFile);

    if (!loadDimacsGraph(filename, edges, s, t) || s == -1 || t == -1) {
        out << "ERROR\n";
        return;
    }

    unsigned long long startCycles = __rdtsc();
    auto startTime = chrono::high_resolution_clock::now();

    long long maxFlow = 0;
    if (algo == "Ford-Fulkerson") maxFlow = fordFulkerson(edges, s, t);
    else if (algo == "EdmondsKarp") maxFlow = edmondsKarp(edges, s, t);
    else if (algo == "Dinic") maxFlow = dinic(edges, s, t);
    else if (algo == "PushRelabel") maxFlow = pushRelabel(edges, s, t);

    auto endTime = chrono::high_resolution_clock::now();
    unsigned long long endCycles = __rdtsc();

    long long micros = chrono::duration_cast<chrono::microseconds>(endTime - startTime).count();
    unsigned long long cycles = (endCycles >= startCycles) ? (endCycles - startCycles) : 0;
    double ramMB = getPeakRamMB(GetCurrentProcess());

    out << maxFlow << " " << cycles << " " << micros << " " << fixed << setprecision(4) << ramMB << "\n";
}

void cleanupAndAbort(ostream& out, const string& tempFile, const string& statusMsg) {
    DeleteFileA(tempFile.c_str());
    printBoth(out, statusMsg);
}

void runAlgorithmWithProcessTimeout(
    ostream& out,
    const string& selfExe,
    const string& algoName,
    const string& graphFile,
    int runs = 10,
    DWORD timeoutMs = 3600000)
{
    printBoth(out, "\n" + algoName + "\n");

    string tempFile = "temp_result_" + algoName + ".txt";
    string cmd = "\"" + selfExe + "\" --run-worker \"" + algoName + "\" \"" + graphFile + "\" \"" + tempFile + "\"";

    long long maxFlow = 0;
    vector<unsigned long long> cycles(runs, 0);
    vector<long long> micros(runs, 0);
    vector<double> ramMB(runs, 0.0);

    for (int run = 0; run < runs; run++) {
        STARTUPINFOA si = {};
        si.cb = sizeof(si);
        PROCESS_INFORMATION pi = {};

        if (!CreateProcessA(NULL, &cmd[0], NULL, NULL, FALSE, 0, NULL, NULL, &si, &pi)) {
            printBoth(out, " Status: Erro ao iniciar processo.\n");
            return;
        }

        DWORD waitResult = WaitForSingleObject(pi.hProcess, timeoutMs);

        if (waitResult == WAIT_TIMEOUT) {
            double timeoutRamMB = getPeakRamMB(pi.hProcess);
            TerminateProcess(pi.hProcess, 1);
            WaitForSingleObject(pi.hProcess, INFINITE);
            CloseHandle(pi.hProcess);
            CloseHandle(pi.hThread);

            ostringstream oss;
            oss << " Status: TIMEOUT | RAM: " << fixed << setprecision(2) << timeoutRamMB << " MB\n";
            cleanupAndAbort(out, tempFile, oss.str());
            return;
        }

        CloseHandle(pi.hProcess);
        CloseHandle(pi.hThread);

        ifstream temp(tempFile);
        string status;
        if (!(temp >> status)) {
            cleanupAndAbort(out, tempFile, " Status: Falha na leitura dos resultados.\n");
            return;
        }
        if (status == "ERROR") {
            cleanupAndAbort(out, tempFile, " Status: Erro ao carregar grafo no processo filho.\n");
            return;
        }

        maxFlow = stoll(status);
        temp >> cycles[run] >> micros[run] >> ramMB[run];
        DeleteFileA(tempFile.c_str());
    }

    double sumCycles = 0.0;
    double sumMicros = 0.0;
    double sumRamMB = 0.0;

    for (int i = 0; i < runs; i++) {
        sumCycles += static_cast<double>(cycles[i]);
        sumMicros += static_cast<double>(micros[i]);
        sumRamMB += ramMB[i];
    }

    double avgCycles = sumCycles / runs;
    double avgMicros = sumMicros / runs;
    double avgRamMB = sumRamMB / runs;

    ostringstream oss;
    oss << " Max Flow: " << maxFlow << "\n";
    oss << fixed << setprecision(2);

    for (int i = 0; i < runs; i++) {
        oss << " " << (i + 1) << ": " << cycles[i] << " cycles | " << micros[i] << " microseconds | " << ramMB[i] << " MB\n";
    }
    oss << " Average: " << avgCycles << " cycles | " << avgMicros << " microseconds | " << avgRamMB << " MB\n";

    printBoth(out, oss.str());
}

int main(int argc, char* argv[]) {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    if (argc >= 5 && string(argv[1]) == "--run-worker") {
        runSingleAlgorithm(argv[2], argv[3], argv[4]);
        return 0;
    }

    char currentExePath[MAX_PATH];
    GetModuleFileNameA(NULL, currentExePath, MAX_PATH);

    vector<string> filenames = {
        "dimacs/dimacs_deconv/graph3x3.max/export/graph3x3.max",
        "dimacs/dimacs_deconv/graph5x5.max/export/graph5x5.max",
        "dimacs/dimacs_deeplogismos/deeplogismos.5.bbk.max/deeplogismos.5.bbk.max",
        "dimacs/dimacs_deeplogismos/deeplogismos.7.bbk.max/deeplogismos.7.bbk.max",
        "dimacs/dimacs_deeplogismos/deeplogismos.8.bbk.max/deeplogismos.8.bbk.max",
        "dimacs/dimacs_KZ2/KZ2-tsukuba/export/KZ2-tsukuba/KZ2-tsukuba13.max",
        "dimacs/dimacs_KZ2/KZ2-tsukuba/export/KZ2-tsukuba/KZ2-tsukuba9.max",
        "dimacs/dimacs_KZ2/KZ2-tsukuba/export/KZ2-tsukuba/KZ2-tsukuba3.max"
    };

    ofstream out("results/results.txt");
    if (!out.is_open()) return 1;

    const int numRuns = 10;
    const DWORD timeoutMs = 3600000;

    for (const auto& file : filenames) {
        printBoth(out, "========================================\nArquivo: " + file + "\n========================================\n");

        runAlgorithmWithProcessTimeout(out, currentExePath, "Ford-Fulkerson", file, numRuns, timeoutMs);
        runAlgorithmWithProcessTimeout(out, currentExePath, "EdmondsKarp",   file, numRuns, timeoutMs);
        runAlgorithmWithProcessTimeout(out, currentExePath, "Dinic",         file, numRuns, timeoutMs);
        runAlgorithmWithProcessTimeout(out, currentExePath, "PushRelabel",   file, numRuns, timeoutMs);

        printBoth(out, "\n");
        out.flush();
        cout.flush();
    }

    return 0;
}
