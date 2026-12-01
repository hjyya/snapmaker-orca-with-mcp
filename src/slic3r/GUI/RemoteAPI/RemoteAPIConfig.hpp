// src/slic3r/GUI/RemoteAPI/RemoteAPIConfig.hpp
#ifndef slic3r_RemoteAPIConfig_hpp_
#define slic3r_RemoteAPIConfig_hpp_

#include <string>

namespace Slic3r { namespace GUI { namespace RemoteAPI {

// Persisted in AppConfig (main-thread only: load()/save() must run on the GUI thread).
struct Config
{
    bool        enabled  { false };
    int         port     { 13130 };
    bool        bind_lan { false };
    bool        notify   { true };  // toast in-app when the API changes state
    std::string token;

    static Config      load();
    void               save() const;

    // Discovery for the orcaslicer-mcp connector. It finds builds by reading a file,
    // and it looks in upstream OrcaSlicer's data folder - which this fork does not use
    // (Snapmaker Orca keeps Snapmaker_Orca.conf). While the API runs, publish the same
    // plugin-style connection.json it already knows how to read; remove it on stop.
    void write_discovery() const;
    static void remove_discovery();
    // 32 hex chars from std::random_device. Not for cryptographic secrets in
    // general, but fine for a LAN API token.
    static std::string generate_token();
};

}}} // namespace

#endif
