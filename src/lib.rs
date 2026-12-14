//! Iris protocol-2 basic plugin (`yourname.hello`): per-window status badge and command.

use iris_plugin_sdk::{
    api::v2::{ErrorCode, HostCommand, HostEvent},
    client::Host,
    serde_json::Value,
    ui::{StatusBadgeBuilder, toast},
    window::WindowMap,
};

#[derive(Default)]
struct WindowState {
    clicks: u64,
}

#[derive(Default)]
pub struct Plugin {
    windows: WindowMap<WindowState>,
}

impl Plugin {
    pub fn on_event<H: Host>(
        &mut self,
        _host: &mut H,
        event: HostEvent<Value>,
    ) -> Result<Vec<HostCommand>, ErrorCode> {
        match event {
            HostEvent::WindowClosed { window } => {
                self.windows.remove(window);
                Ok(Vec::new())
            }
            HostEvent::Shutdown => {
                self.windows.clear();
                Ok(Vec::new())
            }
            HostEvent::Window {
                window,
                generation,
                body,
            } => Ok(self
                .windows
                .route(
                    window,
                    generation,
                    |state, _old, _new| state.clicks = 0,
                    |state| match *body {
                        HostEvent::WindowOpened { .. } | HostEvent::MediaOpened { .. } => {
                            vec![render_badge(state.clicks)]
                        }
                        HostEvent::Command { id, .. } | HostEvent::Action { id, .. }
                            if id == "ping" =>
                        {
                            state.clicks = state.clicks.saturating_add(1);
                            vec![
                                render_badge(state.clicks),
                                toast(format!("Hello Iris: 已触发 {} 次", state.clicks)),
                            ]
                        }
                        _ => Vec::new(),
                    },
                )
                .unwrap_or_default()),
            _ => Ok(Vec::new()),
        }
    }
}

fn render_badge(clicks: u64) -> HostCommand {
    StatusBadgeBuilder::new("status", format!("Hello Iris · {clicks}"))
        .tooltip("点击触发示例命令")
        .action("ping")
        .into_command()
}

iris_plugin_sdk::export_typed_plugin!(Plugin, |plugin, event| {
    let mut host = iris_plugin_sdk::client::WasmHost;
    plugin.on_event(&mut host, event)
});

#[cfg(test)]
mod tests {
    use super::Plugin;
    use iris_plugin_sdk::{
        api::v2::{Generation, HostCommand, HostEvent, Id},
        testing::{MockHost, scoped_event},
    };

    #[test]
    fn command_increments_badge_and_resets_on_generation_change() {
        let mut plugin = Plugin::default();
        let mut host = MockHost::default();
        let gen0 = Generation::default();
        let gen1 = Generation {
            media: Id(1),
            ..gen0
        };

        let ping = HostEvent::Command {
            id: "ping".into(),
            snapshot: None,
        };
        let cmds = plugin
            .on_event(&mut host, scoped_event(1, gen0, ping.clone()))
            .unwrap();
        assert_eq!(cmds.len(), 2);
        assert!(matches!(
            &cmds[0],
            HostCommand::SetStatuses { badges } if badges.len() == 1
        ));
        assert!(matches!(cmds[1], HostCommand::ShowToast { .. }));

        let cmds = plugin
            .on_event(&mut host, scoped_event(1, gen1, ping))
            .unwrap();
        match &cmds[0] {
            HostCommand::SetStatuses { badges } => {
                assert_eq!(badges.len(), 1);
                assert!(badges[0].text.ends_with("1"));
            }
            other => panic!("unexpected command: {other:?}"),
        }

        assert!(
            plugin
                .on_event(&mut host, HostEvent::WindowClosed { window: Id(1) })
                .unwrap()
                .is_empty()
        );
    }
}
