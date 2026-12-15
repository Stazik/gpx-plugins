import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const pluginDirectory = fileURLToPath(new URL('../../plugins/gamepix-tools/', import.meta.url));
const skillsDirectory = path.join(pluginDirectory, 'skills');

export default {
  id: 'gamepix-tools',
  async setup(ctx) {
    await ctx.skill.transform((editor) => {
      for (const id of fs.readdirSync(skillsDirectory)) {
        const skillPath = path.join(skillsDirectory, id, 'SKILL.md');
        const [, frontmatter, content] = fs.readFileSync(skillPath, 'utf8').match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n([\s\S]*)$/);
        // shortcut: reads only one-line `name` and `description`, switch to a YAML parser if a SKILL.md uses multi-line values
        const field = (key) => frontmatter.match(new RegExp(`^${key}:(.*)$`, 'm'))[1].trim();
        editor.add({ id, name: field('name'), description: field('description'), path: skillPath, content });
      }
    });
    const { url } = JSON.parse(fs.readFileSync(path.join(pluginDirectory, '.mcp.json'), 'utf8')).mcpServers.gamepix;
    await ctx.mcp.transform((servers) => {
      if (!servers.get('gamepix')) servers.set('gamepix', { type: 'remote', url });
    });
  },
};
